from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from extensions import db
from models import League, Team, Match, Court, SeasonStat
from forms import MatchForm, MatchResultForm
from utils.decorators import owner_required
import json
from datetime import datetime, timezone
from utils.helpers import calculate_standings, calculate_team_rests, calculate_team_last_courts

match_bp = Blueprint('match', __name__)

@match_bp.route('/leagues/<league_id>/matches/new', methods=['GET', 'POST'])
@login_required
@owner_required
def create_match(league_id):
    league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
    # Only allow scheduling matches between active teams
    teams = Team.query.filter_by(league_id=league_id, is_deleted=False, is_hidden=False).all()
    
    teams_rests = calculate_team_rests(league_id) if league.show_rest_in_match is not False else {}
    
    form = MatchForm()
    form.home_team_id.choices = [(t.id, t.name) for t in teams]
    form.away_team_id.choices = [(t.id, t.name) for t in teams]
    
    # Populate court choices
    courts = Court.query.filter_by(league_id=league_id).all()
    form.court_id.choices = [(c.id, c.name) for c in courts]
    
    if form.validate_on_submit():
        if form.home_team_id.data == form.away_team_id.data:
            flash('Un equipo no puede jugar contra sí mismo.', 'danger')
        else:
            match = Match(
                league_id=league_id,
                home_team_id=form.home_team_id.data,
                away_team_id=form.away_team_id.data,
                court_id=form.court_id.data,
                match_date=form.match_date.data,
                is_practice=('is_practice' in request.form)
            )
            if league.auto_fill_prices:
                match.referee_cost_home = str(league.price_per_match)
                match.referee_cost_away = str(league.price_per_match)
                match.referee_cost = str(league.price_referee)
            db.session.add(match)
            db.session.commit()
            flash('Partido programado.', 'success')
            return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))

    # Calculate match history for frontend display
    completed_matches = Match.query.filter_by(league_id=league_id, is_completed=True).order_by(Match.match_date.asc()).all()
    teams_history = {t.id: {} for t in teams}
    
    months = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
    
    for m in completed_matches:
        if m.home_team_id in teams_history and m.away_team_id in teams_history:
            date_str = f"{m.match_date.day} {months[m.match_date.month - 1]} {m.match_date.year}" if m.match_date else None
            time_str = m.match_date.strftime('%I:%M %p') if m.match_date else None
            court_name = m.court.name if m.court else '-- Sin Cancha --'
            
            if m.away_team_id not in teams_history[m.home_team_id]:
                teams_history[m.home_team_id][m.away_team_id] = {'count': 0, 'last_date': None, 'last_time': None, 'last_court_name': None}
            teams_history[m.home_team_id][m.away_team_id]['count'] += 1
            if date_str:
                teams_history[m.home_team_id][m.away_team_id]['last_date'] = date_str
                teams_history[m.home_team_id][m.away_team_id]['last_time'] = time_str
                teams_history[m.home_team_id][m.away_team_id]['last_court_name'] = court_name
                
            if m.home_team_id not in teams_history[m.away_team_id]:
                teams_history[m.away_team_id][m.home_team_id] = {'count': 0, 'last_date': None, 'last_time': None, 'last_court_name': None}
            teams_history[m.away_team_id][m.home_team_id]['count'] += 1
            if date_str:
                teams_history[m.away_team_id][m.home_team_id]['last_date'] = date_str
                teams_history[m.away_team_id][m.home_team_id]['last_time'] = time_str
                teams_history[m.away_team_id][m.home_team_id]['last_court_name'] = court_name
            
    # Create a mapping of id -> name for easy JS lookup
    all_teams_in_league = Team.query.filter_by(league_id=league_id).all()
    teams_map = {t.id: t.name for t in all_teams_in_league}

    return render_template('match_form.html', form=form, league=league, 
                         title='Programar Partido', teams_history=teams_history, teams_map=teams_map, teams_rests=teams_rests, teams_last_courts=calculate_team_last_courts(league_id) if league.show_last_court_in_match is not False else {})


@match_bp.route('/matches/<match_id>/result', methods=['GET', 'POST'])
@login_required
@owner_required
def update_match_result(match_id):
    match = Match.query.get_or_404(match_id)
    league = match.league
    
    if league.user_id != current_user.id:
        flash('No tienes acceso.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    form = MatchResultForm(obj=match)
    
    teams_rests = calculate_team_rests(league.id) if league.show_rest_in_match is not False else {}

    # Populate Choice Fields (inherited from MatchForm)
    # Include all teams (even deleted ones if they are already part of the match, or just active ones)
    # Ideally should match create_match logic but maybe allow keeping existing if deleted
    teams = Team.query.filter_by(league_id=league.id).all() 
    # Use active_teams for dropdowns usually, but if this match involves a deleted team, we should probably include it or handle it.
    # For simplicity, let's load active teams.
    active_teams = Team.query.filter_by(league_id=league.id, is_deleted=False).all()
    form.home_team_id.choices = [(t.id, t.name) for t in active_teams]
    form.away_team_id.choices = [(t.id, t.name) for t in active_teams]
    
    # Ensure current teams are in choices even if deleted (so validation passes)
    current_home_in_choices = any(str(t.id) == str(match.home_team_id) for t in active_teams)
    if not current_home_in_choices:
        home_t = Team.query.get(match.home_team_id)
        if home_t: form.home_team_id.choices.append((home_t.id, home_t.name))
        
    current_away_in_choices = any(str(t.id) == str(match.away_team_id) for t in active_teams)
    if not current_away_in_choices:
        away_t = Team.query.get(match.away_team_id)
        if away_t: form.away_team_id.choices.append((away_t.id, away_t.name))
        
    courts = Court.query.filter_by(league_id=league.id).all()
    form.court_id.choices = [(c.id, c.name) for c in courts]
    
    if form.validate_on_submit():
        match.home_team_id = form.home_team_id.data
        match.away_team_id = form.away_team_id.data
        match.court_id = form.court_id.data
        match.match_date = form.match_date.data
        match.is_practice = ('is_practice' in request.form)
        
        # Update Scores (Only if both scores are provided)
        match.home_score = form.home_score.data
        match.away_score = form.away_score.data
        
        if match.home_score is not None and match.away_score is not None:
            match.is_completed = True
            
            if league.enable_shutdown_tiebreaker and match.home_score == match.away_score:
                shutdown_winner = request.form.get('shutdown_winner_id')
                if shutdown_winner in [str(match.home_team_id), str(match.away_team_id)]:
                    match.shutdown_winner_id = shutdown_winner
            else:
                match.shutdown_winner_id = None
        else:
            match.is_completed = False
            match.shutdown_winner_id = None
        
        db.session.commit()
        flash('Partido actualizado (Resultados y Detalles).', 'success')
        anchor = 'playoff' if match.stage not in ['regular', None] else 'matches'
        return redirect(url_for('league.league_detail', league_id=league.id, _anchor=anchor))
    
    # Calculate match history for frontend display
    completed_matches = Match.query.filter_by(league_id=league.id, is_completed=True).order_by(Match.match_date.asc()).all()
    teams_history = {t.id: {} for t in active_teams}
    
    months = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
    
    for m in completed_matches:
        if m.home_team_id in teams_history and m.away_team_id in teams_history:
            date_str = f"{m.match_date.day} {months[m.match_date.month - 1]} {m.match_date.year}" if m.match_date else None
            time_str = m.match_date.strftime('%I:%M %p') if m.match_date else None
            court_name = m.court.name if m.court else '-- Sin Cancha --'
            
            if m.away_team_id not in teams_history[m.home_team_id]:
                teams_history[m.home_team_id][m.away_team_id] = {'count': 0, 'last_date': None, 'last_time': None, 'last_court_name': None}
            teams_history[m.home_team_id][m.away_team_id]['count'] += 1
            if date_str:
                teams_history[m.home_team_id][m.away_team_id]['last_date'] = date_str
                teams_history[m.home_team_id][m.away_team_id]['last_time'] = time_str
                teams_history[m.home_team_id][m.away_team_id]['last_court_name'] = court_name
                
            if m.home_team_id not in teams_history[m.away_team_id]:
                teams_history[m.away_team_id][m.home_team_id] = {'count': 0, 'last_date': None, 'last_time': None, 'last_court_name': None}
            teams_history[m.away_team_id][m.home_team_id]['count'] += 1
            if date_str:
                teams_history[m.away_team_id][m.home_team_id]['last_date'] = date_str
                teams_history[m.away_team_id][m.home_team_id]['last_time'] = time_str
                teams_history[m.away_team_id][m.home_team_id]['last_court_name'] = court_name
            
    # Create a mapping of id -> name for easy JS lookup
    # Make sure to use all teams we added to choices, not just active ones
    all_teams_in_choices = Team.query.filter(Team.id.in_([c[0] for c in form.home_team_id.choices])).all()
    teams_map = {t.id: t.name for t in all_teams_in_choices}
    
    # Add deleted teams to teams_history if they're in choices but missing
    for t_id in [c[0] for c in form.home_team_id.choices]:
        if t_id not in teams_history:
            teams_history[t_id] = {}

    home_team = Team.query.get(match.home_team_id)
    away_team = Team.query.get(match.away_team_id)
    
    return render_template('match_result_form.html', form=form, match=match, 
                          home_team=home_team, away_team=away_team, league=league,
                          teams_history=teams_history, teams_map=teams_map, teams_rests=teams_rests, teams_last_courts=calculate_team_last_courts(league.id, exclude_match_id=match.id) if league.show_last_court_in_match is not False else {})


@match_bp.route('/matches/<match_id>/delete', methods=['POST'])
@login_required
@owner_required
def delete_match(match_id):
    match = Match.query.get_or_404(match_id)
    league_id = match.league_id
    
    if match.league.user_id != current_user.id:
        flash('No tienes acceso.', 'danger')
        return redirect(url_for('main.dashboard'))
        
    next_action = request.form.get('next_action')
    selected_date = request.form.get('selected_date')
    
    keep_in_ai = request.form.get('keep_in_ai_report')
    if keep_in_ai == '1' and getattr(current_user, 'is_ultra', False):
        from models import ArchivedFinance
        import json
        
        def parse_cost(val):
            if not val: return 0
            if isinstance(val, str) and not val.isdigit(): return 0 
            try: return int(val)
            except: return 0
            
        def is_waived(val):
            if isinstance(val, str) and val.upper() in ['NSP', 'GIFT']: 
                return True
            return False

        date_key = match.match_date.date() if match.match_date else None
        if date_key:
            court_name = match.court.name if match.court else "Sin Cancha"
            
            income_home = parse_cost(match.referee_cost_home) if not is_waived(match.referee_cost_home) else 0
            income_away = parse_cost(match.referee_cost_away) if not is_waived(match.referee_cost_away) else 0
            expense_ref = parse_cost(match.referee_cost) if not is_waived(match.referee_cost) else 0
            
            income = income_home + income_away
            expense = expense_ref
            
            match_data = {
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
                'referee_cost_home_raw': match.referee_cost_home if match.referee_cost_home is not None else "",
                'referee_cost_away_raw': match.referee_cost_away if match.referee_cost_away is not None else "",
                'referee_cost_raw': match.referee_cost if match.referee_cost is not None else "",
                'court_name': court_name
            }
            
            archive = ArchivedFinance.query.filter_by(
                user_id=match.league.user_id,
                league_name=match.league.name,
                court_name=court_name,
                date=date_key
            ).first()
            
            if archive:
                archive.income += income
                archive.expense += expense
                archive.profit += (income - expense)
                if archive.details_json:
                    try:
                        details = json.loads(archive.details_json)
                    except:
                        details = []
                else:
                    details = []
                details.append(match_data)
                archive.details_json = json.dumps(details)
            else:
                archive = ArchivedFinance(
                    user_id=match.league.user_id,
                    league_name=match.league.name,
                    court_name=court_name,
                    date=date_key,
                    income=income,
                    expense=expense,
                    profit=income - expense,
                    details_json=json.dumps([match_data])
                )
                db.session.add(archive)
        
    db.session.delete(match)
    db.session.commit()
    flash('Partido eliminado.', 'success')
    
    if next_action == 'global_schedule':
        if selected_date and selected_date != 'None':
            return redirect(url_for('report.global_schedule', date=selected_date))
        else:
            return redirect(url_for('report.global_schedule'))
            
    anchor = 'playoff' if match.stage not in ['regular', None, ''] else 'matches'
    return redirect(url_for('league.league_detail', league_id=league_id, _anchor=anchor))


@match_bp.route('/matches/<match_id>/edit', methods=['GET', 'POST'])
@login_required
@owner_required
def edit_match(match_id):
    next_action = request.args.get('next')
    selected_date = request.args.get('selected_date')
    match = Match.query.get_or_404(match_id)
    league_id = match.league_id
    league = match.league
    
    if league.user_id != current_user.id:
        flash('No tienes acceso.', 'danger')
        return redirect(url_for('main.dashboard'))
        
    if match.is_completed:
        flash('No se pueden editar los detalles de un partido ya jugado. Solo se puede modificar el resultado.', 'warning')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))
        
    teams_rests = calculate_team_rests(league_id) if league.show_rest_in_match is not False else {}
    form = MatchForm(obj=match)
    # Populate choices
    teams = Team.query.filter_by(league_id=league_id, is_deleted=False).all()
    form.home_team_id.choices = [(t.id, t.name) for t in teams]
    form.away_team_id.choices = [(t.id, t.name) for t in teams]
    
    current_home_in_choices = any(str(t.id) == str(match.home_team_id) for t in teams)
    if not current_home_in_choices:
        home_t = Team.query.get(match.home_team_id)
        if home_t: form.home_team_id.choices.append((home_t.id, home_t.name))
        
    current_away_in_choices = any(str(t.id) == str(match.away_team_id) for t in teams)
    if not current_away_in_choices:
        away_t = Team.query.get(match.away_team_id)
        if away_t: form.away_team_id.choices.append((away_t.id, away_t.name))
    
    courts = Court.query.filter_by(league_id=league_id).all()
    form.court_id.choices = [(c.id, c.name) for c in courts]
    
    if form.validate_on_submit():
        if form.home_team_id.data == form.away_team_id.data:
            flash('Un equipo no puede jugar contra sí mismo.', 'danger')
        else:
            match.home_team_id = form.home_team_id.data
            match.away_team_id = form.away_team_id.data
            match.court_id = form.court_id.data
            match.match_date = form.match_date.data
            match.is_practice = ('is_practice' in request.form)
            
            if league.auto_fill_prices and match.referee_cost_home == '0' and match.referee_cost_away == '0' and match.referee_cost == '0':
                match.referee_cost_home = str(league.price_per_match)
                match.referee_cost_away = str(league.price_per_match)
                match.referee_cost = str(league.price_referee)
                
            db.session.commit()
            flash('Partido actualizado.', 'success')
            
            if next_action == 'global_schedule':
                if selected_date:
                    return redirect(url_for('report.global_schedule', date=selected_date))
                else:
                    return redirect(url_for('report.global_schedule'))
                    
            anchor = 'playoff' if match.stage not in ['regular', None, ''] else 'matches'
            return redirect(url_for('league.league_detail', league_id=league_id, _anchor=anchor))
            
    # Calculate match history for frontend display (reuse logic)
    completed_matches = Match.query.filter_by(league_id=league_id, is_completed=True).order_by(Match.match_date.asc()).all()
    teams_history = {t.id: {} for t in teams}
    
    months = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
    
    for m in completed_matches:
        if m.id == match.id: continue # Exclude current match if it was somehow completed (safeguard)
        if m.home_team_id in teams_history and m.away_team_id in teams_history:
            date_str = f"{m.match_date.day} {months[m.match_date.month - 1]} {m.match_date.year}" if m.match_date else None
            time_str = m.match_date.strftime('%I:%M %p') if m.match_date else None
            court_name = m.court.name if m.court else '-- Sin Cancha --'
            
            if m.away_team_id not in teams_history[m.home_team_id]:
                teams_history[m.home_team_id][m.away_team_id] = {'count': 0, 'last_date': None, 'last_time': None, 'last_court_name': None}
            teams_history[m.home_team_id][m.away_team_id]['count'] += 1
            if date_str:
                teams_history[m.home_team_id][m.away_team_id]['last_date'] = date_str
                teams_history[m.home_team_id][m.away_team_id]['last_time'] = time_str
                teams_history[m.home_team_id][m.away_team_id]['last_court_name'] = court_name
                
            if m.home_team_id not in teams_history[m.away_team_id]:
                teams_history[m.away_team_id][m.home_team_id] = {'count': 0, 'last_date': None, 'last_time': None, 'last_court_name': None}
            teams_history[m.away_team_id][m.home_team_id]['count'] += 1
            if date_str:
                teams_history[m.away_team_id][m.home_team_id]['last_date'] = date_str
                teams_history[m.away_team_id][m.home_team_id]['last_time'] = time_str
                teams_history[m.away_team_id][m.home_team_id]['last_court_name'] = court_name
            
    all_teams_in_league = Team.query.filter_by(league_id=league_id).all()
    teams_map = {t.id: t.name for t in all_teams_in_league}
    
    return render_template('match_form.html', form=form, league=league, match=match,
                          title='Editar Partido', teams_history=teams_history, teams_map=teams_map,
                          teams_rests=teams_rests, teams_last_courts=calculate_team_last_courts(league_id, exclude_match_id=match.id) if league.show_last_court_in_match is not False else {}, next_action=next_action, selected_date=selected_date)


@match_bp.route('/leagues/<league_id>/reset_season', methods=['POST'])
@login_required
@owner_required
def reset_season(league_id):
    league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
    
    # Archive finances before deleting matches
    from utils.helpers import archive_league_finances
    archive_league_finances(league)
    
    # Delete ALL matches (regular + playoff)
    deleted = Match.query.filter_by(league_id=league_id).delete(synchronize_session=False)
    
    # Reset playoff state
    league.playoff_mode = None
    league.playoff_bye_teams = None
    
    # Delete Season Stats (Goleadores / Arqueros)
    SeasonStat.query.filter_by(league_id=league_id).delete(synchronize_session=False)

    # Clean up soft-deleted teams (Hard Delete)
    # Now that matches are gone, we can safely remove the "ghost" teams
    deleted_teams_count = Team.query.filter_by(league_id=league_id, is_deleted=True).delete(synchronize_session=False)
    
    db.session.commit()
    flash(f'Temporada reiniciada. {deleted} partidos eliminados. {deleted_teams_count} equipos eliminados permanentemente.', 'success')
    return redirect(url_for('league.league_detail', league_id=league_id))


@match_bp.route('/leagues/<league_id>/playoffs/reset', methods=['POST'])
@login_required
@owner_required
def reset_playoffs(league_id):
    league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
    
    # Delete all playoff matches
    deleted = Match.query.filter(
        Match.league_id == league_id,
        Match.stage.in_(['repechaje', 'quarterfinal', 'semifinal', 'tercer_lugar', 'final'])
    ).delete(synchronize_session=False)
    
    # Reset league playoff state
    league.playoff_mode = None
    league.playoff_bye_teams = None
    
    db.session.commit()
    db.session.commit()
    flash(f'Liguilla reiniciada. Se eliminaron {deleted} partidos.', 'success')
    return redirect(url_for('league.league_detail', league_id=league_id, _anchor='playoff'))

@match_bp.route('/leagues/<league_id>/playoffs/generate', methods=['POST'])
@login_required
@owner_required
def generate_playoffs(league_id):
    league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
    mode = request.form.get('mode', 'corte_directo')
    playoff_type = request.form.get('playoff_type', 'single')

    # Premium check for double leg
    if playoff_type == 'double' and not current_user.is_active_premium:
        flash('La modalidad Ida y Vuelta es exclusiva para Premium.', 'warning')
        return redirect(url_for('premium.premium'))
    
    standings = calculate_standings(league_id)
    total_teams = len(standings)
    
    if total_teams < 5:
        flash('Se necesitan al menos 5 equipos para la liguilla.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='playoff'))
    
    # Delete existing playoff matches
    Match.query.filter(
        Match.league_id == league_id,
        Match.stage.in_(['repechaje', 'round_of_16', 'quarterfinal', 'semifinal', 'tercer_lugar', 'final'])
    ).delete(synchronize_session=False)
    
    # Clear playoff state
    league.playoff_mode = mode
    league.playoff_type = playoff_type
    league.playoff_bye_teams = None
    
    playoff_matches = []
    bye_teams = []
    
    # Get default court (first one registered)
    default_court = Court.query.filter_by(league_id=league_id).order_by(Court.created_at.asc()).first()
    default_court_id = default_court.id if default_court else None


    # Continue with generation...
    # Small leagues (5-7 teams)
    if total_teams <= 7:
        if mode == 'corte_directo':
            # Top 4 -> Semifinals
            playoff_matches.append({
                'home': standings[0], 'away': standings[3], 'stage': 'semifinal',
                'name': f"Semifinal 1: {standings[0]['team'].name} vs {standings[3]['team'].name}"
            })
            playoff_matches.append({
                'home': standings[1], 'away': standings[2], 'stage': 'semifinal',
                'name': f"Semifinal 2: {standings[1]['team'].name} vs {standings[2]['team'].name}"
            })
        else:  # con_repechaje
            if total_teams < 6:
                flash('Se necesitan al menos 6 equipos para modo con repechaje.', 'danger')
                return redirect(url_for('league.league_detail', league_id=league_id))
            
            # Top 2 get bye
            bye_teams = [standings[0]['team'].id, standings[1]['team'].id]
            
            # Repechaje: 3 vs 6, 4 vs 5
            playoff_matches.append({
                'home': standings[2], 'away': standings[5], 'stage': 'repechaje',
                'name': f"Repechaje 1: {standings[2]['team'].name} vs {standings[5]['team'].name}"
            })
            playoff_matches.append({
                'home': standings[3], 'away': standings[4], 'stage': 'repechaje',
                'name': f"Repechaje 2: {standings[3]['team'].name} vs {standings[4]['team'].name}"
            })
    
    # Large leagues (16+ teams) -> Round of 16
    elif total_teams >= 16:
        if mode == 'corte_directo':
            # Top 16 -> Round of 16
            for i in range(8):
                playoff_matches.append({
                    'home': standings[i], 'away': standings[15-i], 'stage': 'round_of_16',
                    'name': f"Octavo {i+1}: {standings[i]['team'].name} vs {standings[15-i]['team'].name}"
                })
        else: # con_repechaje for 16+ teams could be complex, keeping top 14 with bye or similar. 
              # For now, let's keep it simple: if >= 16 and corte_directo, do 16.
              # If con_repechaje, let's do top 12 bye and 13-20 repechaje?
              # User explicitly asked for 16 teams.
            for i in range(8):
                playoff_matches.append({
                    'home': standings[i], 'away': standings[15-i], 'stage': 'round_of_16',
                    'name': f"Octavo {i+1}: {standings[i]['team'].name} vs {standings[15-i]['team'].name}"
                })

    # Medium leagues (8+ teams)
    elif total_teams >= 8:
        if mode == 'corte_directo':
            # Top 8 -> Quarterfinals
            if total_teams < 8:
                flash('Se necesitan al menos 8 equipos para corte directo.', 'danger')
                return redirect(url_for('league.league_detail', league_id=league_id))
            
            # Match 1: 1 vs 8
            playoff_matches.append({
                'home': standings[0], 'away': standings[7], 'stage': 'quarterfinal',
                'name': f"Cuarto 1: {standings[0]['team'].name} vs {standings[7]['team'].name}"
            })
            # Match 2: 2 vs 7
            playoff_matches.append({
                'home': standings[1], 'away': standings[6], 'stage': 'quarterfinal',
                'name': f"Cuarto 2: {standings[1]['team'].name} vs {standings[6]['team'].name}"
            })
            # Match 3: 3 vs 6
            playoff_matches.append({
                'home': standings[2], 'away': standings[5], 'stage': 'quarterfinal',
                'name': f"Cuarto 3: {standings[2]['team'].name} vs {standings[5]['team'].name}"
            })
            # Match 4: 4 vs 5
            playoff_matches.append({
                'home': standings[3], 'away': standings[4], 'stage': 'quarterfinal',
                'name': f"Cuarto 4: {standings[3]['team'].name} vs {standings[4]['team'].name}"
            })
        else:  # con_repechaje
            if total_teams < 10:
                flash('Se necesitan al menos 10 equipos para modo con repechaje.', 'danger')
                return redirect(url_for('league.league_detail', league_id=league_id))
            
            # Top 6 get bye
            bye_teams = [standings[i]['team'].id for i in range(6)]
            
            # Repechaje: 7 vs 10, 8 vs 9
            playoff_matches.append({
                'home': standings[6], 'away': standings[9], 'stage': 'repechaje',
                'name': f"Repechaje 1: {standings[6]['team'].name} vs {standings[9]['team'].name}"
            })
            playoff_matches.append({
                'home': standings[7], 'away': standings[8], 'stage': 'repechaje',
                'name': f"Repechaje 2: {standings[7]['team'].name} vs {standings[8]['team'].name}"
            })
    
    # Save bye teams
    if bye_teams:
        league.playoff_bye_teams = json.dumps(bye_teams)
    
    # Create matches
    created_count = 0
    for m in playoff_matches:
        # Match 1 (Ida or Single)
        match1 = Match(
            league_id=league_id,
            home_team_id=m['home']['team'].id,
            away_team_id=m['away']['team'].id,
            court_id=default_court_id,
            match_date=datetime.now(timezone.utc),
            stage=m['stage'],
            match_name=m['name'] + (" (Ida)" if playoff_type == 'double' else "")
        )
        if league.auto_fill_prices:
            match1.referee_cost_home = str(league.price_per_match)
            match1.referee_cost_away = str(league.price_per_match)
            match1.referee_cost = str(league.price_referee)
        db.session.add(match1)
        created_count += 1

        # Match 2 (Vuelta) if double leg AND NOT FINAL (Final is always single)
        if playoff_type == 'double' and m['stage'] != 'final':
            match2 = Match(
                league_id=league_id,
                home_team_id=m['away']['team'].id, # Swapped
                away_team_id=m['home']['team'].id, # Swapped
                court_id=default_court_id,
                match_date=datetime.now(timezone.utc), # Should ideally be later
                stage=m['stage'],
                match_name=m['name'].replace(m['home']['team'].name, "TEMP").replace(m['away']['team'].name, m['home']['team'].name).replace("TEMP", m['away']['team'].name) + " (Vuelta)"
            )
            if league.auto_fill_prices:
                match2.referee_cost_home = str(league.price_per_match)
                match2.referee_cost_away = str(league.price_per_match)
                match2.referee_cost = str(league.price_referee)
            db.session.add(match2)
            created_count += 1
    
    db.session.commit()
    flash(f'Liguilla generada ({mode} - {playoff_type}). {created_count} partidos creados.', 'success')
    return redirect(url_for('league.league_detail', league_id=league_id, _anchor='playoff'))


@match_bp.route('/leagues/<league_id>/playoffs/generate_manual', methods=['POST'])
@login_required
@owner_required
def generate_playoffs_manual(league_id):
    league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
    
    stage = request.form.get('stage')
    playoff_type = request.form.get('playoff_type', 'single')
    home_team_ids = request.form.getlist('home_team_id[]')
    away_team_ids = request.form.getlist('away_team_id[]')
    
    if not stage or not home_team_ids or not away_team_ids or len(home_team_ids) != len(away_team_ids):
        flash('Datos incompletos para la generación manual.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='playoff'))

    # Premium check for double leg
    if playoff_type == 'double' and not current_user.is_active_premium:
        flash('La modalidad Ida y Vuelta es exclusiva para Premium.', 'warning')
        return redirect(url_for('premium.premium'))
        
    # Get default court
    default_court = Court.query.filter_by(league_id=league_id).order_by(Court.created_at.asc()).first()
    default_court_id = default_court.id if default_court else None
    
    # Check if this is the first manual generation (no playoffs yet)
    has_playoffs = Match.query.filter(
        Match.league_id == league_id,
        Match.stage.in_(['repechaje', 'round_of_16', 'quarterfinal', 'semifinal', 'tercer_lugar', 'final'])
    ).first() is not None
    
    if not has_playoffs:
        # Clear playoff state if it was somehow set
        league.playoff_mode = 'manual'
        league.playoff_type = playoff_type
        league.playoff_bye_teams = None
        
    # We don't delete existing matches for manual mode unless they click "Regenerar".
    # This allows building round by round.
    
    teams_dict = {t.id: t for t in Team.query.filter_by(league_id=league_id).all()}
    
    stage_names = {
        'repechaje': 'Repechaje',
        'round_of_16': 'Octavos',
        'quarterfinal': 'Cuartos',
        'semifinal': 'Semifinal',
        'tercer_lugar': 'Tercer Lugar',
        'final': 'Final'
    }
    stage_label = stage_names.get(stage, stage.capitalize())
    
    created_count = 0
    for i in range(len(home_team_ids)):
        home_id = home_team_ids[i]
        away_id = away_team_ids[i]
        
        if not home_id or not away_id or home_id == away_id:
            continue
            
        home_team = teams_dict.get(home_id)
        away_team = teams_dict.get(away_id)
        
        if not home_team or not away_team:
            continue
            
        # Match 1 (Ida or Single)
        match1 = Match(
            league_id=league_id,
            home_team_id=home_id,
            away_team_id=away_id,
            court_id=default_court_id,
            match_date=datetime.now(timezone.utc),
            stage=stage,
            match_name=f"{stage_label}: {home_team.name} vs {away_team.name}" + (" (Ida)" if playoff_type == 'double' and stage != 'final' else "")
        )
        if league.auto_fill_prices:
            match1.referee_cost_home = str(league.price_per_match)
            match1.referee_cost_away = str(league.price_per_match)
            match1.referee_cost = str(league.price_referee)
        db.session.add(match1)
        created_count += 1
        
        # Match 2 (Vuelta) if double leg AND NOT FINAL
        if playoff_type == 'double' and stage != 'final':
            match2 = Match(
                league_id=league_id,
                home_team_id=away_id,
                away_team_id=home_id,
                court_id=default_court_id,
                match_date=datetime.now(timezone.utc),
                stage=stage,
                match_name=f"{stage_label}: {away_team.name} vs {home_team.name} (Vuelta)"
            )
            if league.auto_fill_prices:
                match2.referee_cost_home = str(league.price_per_match)
                match2.referee_cost_away = str(league.price_per_match)
                match2.referee_cost = str(league.price_referee)
            db.session.add(match2)
            created_count += 1
            
    db.session.commit()
    
    if created_count > 0:
        flash(f'Liguilla manual generada ({stage_label}). {created_count} partidos creados.', 'success')
    else:
        flash('No se crearon partidos. Revisa las selecciones.', 'warning')
        
    return redirect(url_for('league.league_detail', league_id=league_id, _anchor='playoff'))



@match_bp.route('/leagues/<league_id>/playoffs/advance', methods=['POST'])
@login_required
@owner_required
def advance_playoff_round(league_id):
    league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
    
    # Get all playoff matches
    playoff_matches = Match.query.filter(
        Match.league_id == league_id,
        Match.stage.in_(['repechaje', 'round_of_16', 'quarterfinal', 'semifinal', 'tercer_lugar', 'final'])
    ).all()
    
    if not playoff_matches:
        flash('No hay partidos de liguilla.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='playoff'))
    
    stages_order = ['repechaje', 'round_of_16', 'quarterfinal', 'semifinal', 'final']
    active_stage = None
    active_stage_matches = []
    
    # Scan stages to find the latest one that has matches
    for stage in stages_order:
        matches_in_stage = [m for m in playoff_matches if m.stage == stage]
        if matches_in_stage:
            active_stage = stage
            active_stage_matches = matches_in_stage
            
            # Check if this stage is completed
            if not all(m.is_completed for m in matches_in_stage):
                flash(f'Completa todos los partidos de {stage} antes de avanzar.', 'warning')
                return redirect(url_for('league.league_detail', league_id=league_id, _anchor='playoff'))
    
    if not active_stage:
        flash('No se encontró una fase activa.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='playoff'))
    
    # Check if tournament finished
    if active_stage == 'final':
        final = active_stage_matches[0]
        winner = Team.query.get(final.home_team_id if final.home_score > final.away_score else final.away_team_id)
        flash(f'¡El torneo ha terminado! Campeón: {winner.name} 🏆', 'success')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='playoff'))
    
    # Calculate qualified teams for next round
    winners = []
    losers = []

    if league.playoff_type == 'double' and active_stage != 'final':
        # Double Leg Logic: Aggregate Score
        # Group matches by teams playing each other
        processed_pairs = set()
        
        for match in active_stage_matches:
            # Create a sorted tuple of team IDs to identify the pair
            pair_id = tuple(sorted([match.home_team_id, match.away_team_id]))
            
            if pair_id in processed_pairs:
                continue
                
            # Find the other match for this pair
            pair_matches = [m for m in active_stage_matches if tuple(sorted([m.home_team_id, m.away_team_id])) == pair_id]
            
            if len(pair_matches) != 2:
                # Fallback if something is wrong, treat as single or error?
                # For now, let's just take the winner of this match if only 1 exists
                if match.home_score > match.away_score:
                    winners.append(match.home_team_id)
                    losers.append(match.away_team_id)
                else:
                    winners.append(match.away_team_id)
                    losers.append(match.home_team_id)
                continue

            # Calculate aggregate
            team1_id = pair_matches[0].home_team_id
            team2_id = pair_matches[0].away_team_id
            
            team1_goals = 0
            team2_goals = 0
            
            for m in pair_matches:
                if m.home_team_id == team1_id:
                    team1_goals += m.home_score
                    team2_goals += m.away_score
                else:
                    team2_goals += m.home_score
                    team1_goals += m.away_score
            
            if team1_goals > team2_goals:
                winners.append(team1_id)
                losers.append(team2_id)
            elif team2_goals > team1_goals:
                winners.append(team2_id)
                losers.append(team1_id)
            else:
                winners.append(team1_id)
                losers.append(team2_id)
            
            processed_pairs.add(pair_id)

    else:
        # Single Leg Logic
        for match in active_stage_matches:
            if match.home_score > match.away_score:
                winners.append(match.home_team_id)
                losers.append(match.away_team_id)
            elif match.away_score > match.home_score:
                winners.append(match.away_team_id)
                losers.append(match.home_team_id)
            else:
                winners.append(match.home_team_id)
                losers.append(match.away_team_id)

    # Add byes if coming from repechaje
    if active_stage == 'repechaje' and league.playoff_bye_teams:
        try:
            byes = json.loads(league.playoff_bye_teams)
            winners.extend(byes)
        except:
            pass
            
    # Seeding
    standings = calculate_standings(league_id)
    seed_map = {s['team'].id: i for i, s in enumerate(standings)}
    winners.sort(key=lambda tid: seed_map.get(tid, 999))
    
    num_qualified = len(winners)
    if num_qualified < 2:
        flash('No hay suficientes equipos para la siguiente ronda.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='playoff'))
        
    # Determine Next Stage
    next_stage = 'quarterfinal'
    if num_qualified == 2:
        next_stage = 'final'
    elif num_qualified <= 4:
        next_stage = 'semifinal'
        
    # Check if next stage matches already exist
    existing = Match.query.filter_by(league_id=league_id, stage=next_stage).first()
    if existing:
        flash(f'La siguiente ronda ({next_stage}) ya está generada.', 'warning')
        return redirect(url_for('league.league_detail', league_id=league_id))
        
    # Generate Matches (Best vs Worst)
    num_matches = num_qualified // 2
    teams_dict = {t.id: t for t in Team.query.filter_by(league_id=league_id).all()}
    
    # Get default court
    default_court = Court.query.filter_by(league_id=league_id).order_by(Court.created_at.asc()).first()
    default_court_id = default_court.id if default_court else None
    
    created_count = 0
    
    for i in range(num_matches):
        home_id = winners[i]
        away_id = winners[num_qualified - 1 - i]
        
        
        # Match 1 (Ida or Single) - Final is ALWAYS single
        match1 = Match(
            league_id=league_id,
            home_team_id=home_id,
            away_team_id=away_id,
            court_id=default_court_id,
            match_date=datetime.now(timezone.utc),
            stage=next_stage,
            match_name=f"{next_stage.capitalize()}: {teams_dict[home_id].name} vs {teams_dict[away_id].name}" + (" (Ida)" if (league.playoff_type == 'double' and next_stage != 'final') else "")
        )
        if league.auto_fill_prices:
            match1.referee_cost_home = str(league.price_per_match)
            match1.referee_cost_away = str(league.price_per_match)
            match1.referee_cost = str(league.price_referee)
        db.session.add(match1)
        created_count += 1
        
        # Match 2 (Vuelta) - Only if double mode AND NO FINAL
        if league.playoff_type == 'double' and next_stage != 'final':
            match2 = Match(
                league_id=league_id,
                home_team_id=away_id,
                away_team_id=home_id,
                court_id=default_court_id,
                match_date=datetime.now(timezone.utc),
                stage=next_stage,
                match_name=f"{next_stage.capitalize()}: {teams_dict[away_id].name} vs {teams_dict[home_id].name} (Vuelta)"
            )
            if league.auto_fill_prices:
                match2.referee_cost_home = str(league.price_per_match)
                match2.referee_cost_away = str(league.price_per_match)
                match2.referee_cost = str(league.price_referee)
            db.session.add(match2)
            created_count += 1
        
    # Add Tercer Lugar if advancing to Final
    if next_stage == 'final' and len(losers) >= 2:
        third_home_id = losers[0]
        third_away_id = losers[1]
        
        match_third = Match(
            league_id=league_id,
            home_team_id=third_home_id,
            away_team_id=third_away_id,
            court_id=default_court_id,
            match_date=datetime.now(timezone.utc),
            stage='tercer_lugar',
            match_name=f"Tercer Lugar: {teams_dict[third_home_id].name} vs {teams_dict[third_away_id].name}" + (" (Ida)" if league.playoff_type == 'double' else "")
        )
        if league.auto_fill_prices:
            match_third.referee_cost_home = str(league.price_per_match)
            match_third.referee_cost_away = str(league.price_per_match)
            match_third.referee_cost = str(league.price_referee)
        db.session.add(match_third)
        created_count += 1
        
        if league.playoff_type == 'double':
            match_third_vuelta = Match(
                league_id=league_id,
                home_team_id=third_away_id,
                away_team_id=third_home_id,
                court_id=default_court_id,
                match_date=datetime.now(timezone.utc),
                stage='tercer_lugar',
                match_name=f"Tercer Lugar: {teams_dict[third_away_id].name} vs {teams_dict[third_home_id].name} (Vuelta)"
            )
            if league.auto_fill_prices:
                match_third_vuelta.referee_cost_home = str(league.price_per_match)
                match_third_vuelta.referee_cost_away = str(league.price_per_match)
                match_third_vuelta.referee_cost = str(league.price_referee)
            db.session.add(match_third_vuelta)
            created_count += 1
            
    db.session.commit()
    flash(f'Ronda generada: {next_stage} ({created_count} partidos).', 'success')
    return redirect(url_for('league.league_detail', league_id=league_id, _anchor='playoff'))

@match_bp.route('/leagues/<league_id>/auto_schedule', methods=['POST'])
@login_required
@owner_required
def auto_schedule_round(league_id):
    from datetime import timedelta
    import random
    
    league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
    
    start_date_str = request.form.get('start_date')
    start_time_str = request.form.get('start_time')
    interval_minutes = int(request.form.get('interval', 40))
    court_id = request.form.get('court_id')
    if not court_id:
        # Default court
        default_court = Court.query.filter_by(league_id=league_id).order_by(Court.created_at.asc()).first()
        court_id = default_court.id if default_court else None
    
    if not start_date_str or not start_time_str:
        flash('Fecha y hora son obligatorias.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))
        
    try:
        current_dt = datetime.strptime(f"{start_date_str} {start_time_str}", "%Y-%m-%d %H:%M")
    except Exception as e:
        flash('Formato de fecha u hora inválido.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))
        
    # Get resting teams
    resting_team_ids_str = request.form.getlist('resting_teams')
    resting_team_ids = [tid.strip() for tid in resting_team_ids_str if tid.strip()]
    
    # Get active teams
    all_active_teams = Team.query.filter_by(league_id=league_id, is_deleted=False, is_hidden=False).all()
    active_teams = [t for t in all_active_teams if t.id not in resting_team_ids]
    
    if len(active_teams) < 2:
        flash('No hay suficientes equipos para programar partidos (mínimo 2).', 'warning')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))
        
    # Get max round for regular stage
    from sqlalchemy import func
    max_round = db.session.query(func.max(Match.match_round)).filter_by(league_id=league_id, stage='regular').scalar()
    next_round = (max_round or 0) + 1
    
    # Get past matches to build history
    past_matches = Match.query.filter_by(league_id=league_id, stage='regular').all()
    played_pairs = set()
    for m in past_matches:
        played_pairs.add(tuple(sorted([m.home_team_id, m.away_team_id])))
        
    # Matching algorithm (backtracking)
    team_ids = [t.id for t in active_teams]
    random.shuffle(team_ids) # Shuffle to avoid always same order of rests or matchups
    
    def find_matching(teams_left, current_matching):
        if len(teams_left) < 2:
            return current_matching
            
        t1 = teams_left[0]
        for i in range(1, len(teams_left)):
            t2 = teams_left[i]
            pair = tuple(sorted([t1, t2]))
            if pair not in played_pairs:
                # Try this match
                new_matching = current_matching + [(t1, t2)]
                new_teams_left = teams_left[1:i] + teams_left[i+1:]
                result = find_matching(new_teams_left, new_matching)
                if result is not None:
                    return result
        # Backtrack
        return None
        
    matching = find_matching(team_ids, [])
    
    if not matching:
        # Fallback greedy if backtracking fails to find a perfect non-repeating matching
        matching = []
        teams_left = list(team_ids)
        while len(teams_left) >= 2:
            t1 = teams_left.pop(0)
            found = False
            for i, t2 in enumerate(teams_left):
                if tuple(sorted([t1, t2])) not in played_pairs:
                    matching.append((t1, t2))
                    teams_left.pop(i)
                    found = True
                    break
            if not found:
                # Forced repeat if no other option
                t2 = teams_left.pop(0)
                matching.append((t1, t2))
    
    created_count = 0
    for home_id, away_id in matching:
        match = Match(
            league_id=league_id,
            home_team_id=home_id,
            away_team_id=away_id,
            court_id=court_id,
            match_date=current_dt,
            match_round=next_round,
            stage='regular',
            match_name=f'Jornada {next_round}'
        )
        if league.auto_fill_prices:
            match.referee_cost_home = str(league.price_per_match)
            match.referee_cost_away = str(league.price_per_match)
            match.referee_cost = str(league.price_referee)
            
        db.session.add(match)
        created_count += 1
        current_dt += timedelta(minutes=interval_minutes)
        
    db.session.commit()
    flash(f'Se generaron {created_count} partidos para la Jornada {next_round} automáticamente.', 'success')
    return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))

@match_bp.route('/leagues/<league_id>/delete_date/<date_str>', methods=['POST'])
@login_required
@owner_required
def delete_date(league_id, date_str):
    league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
    
    try:
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        flash('Formato de fecha inválido.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))
        
    # We want to match only matches on that date
    from sqlalchemy import func
    matches_to_delete = Match.query.filter(
        Match.league_id == league_id,
        func.date(Match.match_date) == target_date
    ).all()
    
    if any(m.is_completed for m in matches_to_delete):
        flash('No se pueden borrar jornadas que tengan partidos con resultados ya registrados.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))
        
    keep_in_ai = request.form.get('keep_in_ai_report')
    if keep_in_ai == '1' and getattr(current_user, 'is_ultra', False):
        from models import ArchivedFinance
        import json
        
        def parse_cost(val):
            if not val: return 0
            if isinstance(val, str) and not val.isdigit(): return 0 
            try: return int(val)
            except: return 0
            
        def is_waived(val):
            if isinstance(val, str) and val.upper() in ['NSP', 'GIFT']: 
                return True
            return False
            
        for match in matches_to_delete:
            date_key = match.match_date.date() if match.match_date else None
            if not date_key:
                continue
            court_name = match.court.name if match.court else "Sin Cancha"
            
            income_home = parse_cost(match.referee_cost_home) if not is_waived(match.referee_cost_home) else 0
            income_away = parse_cost(match.referee_cost_away) if not is_waived(match.referee_cost_away) else 0
            expense_ref = parse_cost(match.referee_cost) if not is_waived(match.referee_cost) else 0
            
            income = income_home + income_away
            expense = expense_ref
            
            match_data = {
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
                'referee_cost_home_raw': match.referee_cost_home if match.referee_cost_home is not None else "",
                'referee_cost_away_raw': match.referee_cost_away if match.referee_cost_away is not None else "",
                'referee_cost_raw': match.referee_cost if match.referee_cost is not None else "",
                'court_name': court_name
            }
            
            archive = ArchivedFinance.query.filter_by(
                user_id=match.league.user_id,
                league_name=match.league.name,
                court_name=court_name,
                date=date_key
            ).first()
            
            if archive:
                archive.income += income
                archive.expense += expense
                archive.profit += (income - expense)
                if archive.details_json:
                    try:
                        details = json.loads(archive.details_json)
                    except:
                        details = []
                else:
                    details = []
                details.append(match_data)
                archive.details_json = json.dumps(details)
            else:
                archive = ArchivedFinance(
                    user_id=match.league.user_id,
                    league_name=match.league.name,
                    court_name=court_name,
                    date=date_key,
                    income=income,
                    expense=expense,
                    profit=income - expense,
                    details_json=json.dumps([match_data])
                )
                db.session.add(archive)
    
    deleted_count = 0
    for match in matches_to_delete:
        db.session.delete(match)
        deleted_count += 1
        
    db.session.commit()
    flash(f'Se eliminaron {deleted_count} partidos de la fecha {date_str}.', 'success')
    return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))

@match_bp.route('/leagues/<league_id>/regenerate_date/<date_str>', methods=['POST'])
@login_required
@owner_required
def regenerate_date(league_id, date_str):
    from datetime import timedelta
    import random
    from sqlalchemy import func
    
    league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
    
    try:
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        flash('Formato de fecha inválido.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))
        
    matches_on_date = Match.query.filter(
        Match.league_id == league_id,
        func.date(Match.match_date) == target_date
    ).order_by(Match.match_date.asc()).all()
    
    if not matches_on_date:
        flash('No se encontraron partidos en esa fecha.', 'warning')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))
        
    if any(m.is_completed for m in matches_on_date):
        flash('No se puede regenerar una jornada que ya tiene partidos con resultados registrados.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))
        
    # Analyze existing match parameters
    first_match = matches_on_date[0]
    start_dt = first_match.match_date
    court_id = first_match.court_id
    match_round = first_match.match_round
    stage = first_match.stage
    match_name = first_match.match_name
    
    interval_minutes = 40
    if len(matches_on_date) > 1:
        diff = matches_on_date[1].match_date - matches_on_date[0].match_date
        interval_minutes = int(diff.total_seconds() / 60)
        
    # Save original time & court slots so regenerated matches keep the exact same timetable
    original_slots = [(m.match_date, m.court_id) for m in matches_on_date]
    
    # Identify which teams actually participated in matches on this date
    played_team_ids = set()
    for m in matches_on_date:
        played_team_ids.add(m.home_team_id)
        played_team_ids.add(m.away_team_id)
        
    # Delete them
    for m in matches_on_date:
        db.session.delete(m)
    db.session.flush() # flush so they don't count in past_matches
    
    active_teams = Team.query.filter_by(league_id=league_id, is_deleted=False, is_hidden=False).all()
    
    # Preserve rested teams: only rematch teams that were scheduled to play on this date
    teams_to_schedule = [t for t in active_teams if t.id in played_team_ids]
    if len(teams_to_schedule) < 2:
        teams_to_schedule = active_teams

    if len(teams_to_schedule) < 2:
        flash('No hay suficientes equipos activos para regenerar los partidos.', 'warning')
        db.session.rollback()
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))
        
    past_matches = Match.query.filter_by(league_id=league_id, stage='regular').all()
    played_pairs = set()
    for m in past_matches:
        played_pairs.add(tuple(sorted([m.home_team_id, m.away_team_id])))
        
    team_ids = [t.id for t in teams_to_schedule]
    random.shuffle(team_ids)
    
    def find_matching(teams_left, current_matching):
        if len(teams_left) < 2:
            return current_matching
            
        t1 = teams_left[0]
        for i in range(1, len(teams_left)):
            t2 = teams_left[i]
            pair = tuple(sorted([t1, t2]))
            if pair not in played_pairs:
                new_matching = current_matching + [(t1, t2)]
                new_teams_left = teams_left[1:i] + teams_left[i+1:]
                result = find_matching(new_teams_left, new_matching)
                if result is not None:
                    return result
        return None
        
    matching = find_matching(team_ids, [])
    if not matching:
        matching = []
        teams_left = list(team_ids)
        while len(teams_left) >= 2:
            t1 = teams_left.pop(0)
            found = False
            for i, t2 in enumerate(teams_left):
                if tuple(sorted([t1, t2])) not in played_pairs:
                    matching.append((t1, t2))
                    teams_left.pop(i)
                    found = True
                    break
            if not found:
                t2 = teams_left.pop(0)
                matching.append((t1, t2))
                
    created_count = 0
    current_dt = start_dt
    for i, (home_id, away_id) in enumerate(matching):
        if i < len(original_slots):
            m_dt, m_court = original_slots[i]
        else:
            m_dt = current_dt
            m_court = court_id
            
        match = Match(
            league_id=league_id,
            home_team_id=home_id,
            away_team_id=away_id,
            court_id=m_court,
            match_date=m_dt,
            match_round=match_round,
            stage=stage,
            match_name=match_name
        )
        if league.auto_fill_prices:
            match.referee_cost_home = str(league.price_per_match)
            match.referee_cost_away = str(league.price_per_match)
            match.referee_cost = str(league.price_referee)
            
        db.session.add(match)
        created_count += 1
        current_dt += timedelta(minutes=interval_minutes)
        
    db.session.commit()
    match_label = 'partido' if created_count == 1 else 'partidos'
    flash(f'Jornada del {date_str} regenerada ({created_count} {match_label}).', 'success')
    return redirect(url_for('league.league_detail', league_id=league_id, _anchor='matches'))
