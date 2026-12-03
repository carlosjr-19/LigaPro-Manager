from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from extensions import db
from models import League, Team, Match, Player, Court, SeasonStat
from forms import LeagueForm, StatForm, MatchForm
from utils.decorators import owner_required, premium_required
from utils.helpers import calculate_standings, normalize_name, calculate_team_rests, calculate_team_last_courts
from sqlalchemy import or_, func
from datetime import datetime
import json
import requests
from flask import Response, stream_with_context
from collections import OrderedDict

league_bp = Blueprint('league', __name__)

@league_bp.route('/leagues/new', methods=['GET', 'POST'])
@login_required
@owner_required
def create_league():
    # Check league limit for non-premium users
    if not current_user.is_active_premium:
        league_count = League.query.filter_by(user_id=current_user.id).count()
        if league_count >= 3:
            flash('Usuarios gratuitos pueden crear máximo 3 ligas. Actualiza a Premium.', 'warning')
            return redirect(url_for('premium.premium'))
    
    form = LeagueForm()
    if form.validate_on_submit():
        max_teams = form.max_teams.data
        win_points = form.win_points.data
        draw_points = form.draw_points.data
        
        # Enforce Free Tier Limits (Override even if client bypassed disabled inputs)
        if not current_user.is_active_premium:
            max_teams = 10
            win_points = 3
            draw_points = 1
        
        league = League(
            name=form.name.data,
            user_id=current_user.id,
            max_teams=max_teams,
            win_points=win_points,
            draw_points=draw_points,
            num_vueltas=1 # Default
        )
        db.session.add(league)
        db.session.flush() # Get ID
        
        # Create Default Court
        court_name = request.form.get('court_name', 'Cancha Principal')
        if not court_name: court_name = 'Cancha Principal'
        
        default_court = Court(name=court_name, league_id=league.id)
        db.session.add(default_court)
        
        db.session.commit()
        flash('Liga creada exitosamente.', 'success')
        return redirect(url_for('league.league_detail', league_id=league.id))
    
    return render_template('league_form.html', form=form, title='Nueva Liga')


@league_bp.route('/leagues/<league_id>')
@login_required
@owner_required
def league_detail(league_id):
    if current_user.role == 'admin':
        league = League.query.get_or_404(league_id)
    else:
        league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
        
    # Check Access Limit for downgraded users
    from utils.helpers import is_league_accessible
    if not is_league_accessible(current_user.id, league.id):
        flash('Has excedido tu límite de ligas gratuitas. Actualiza a Premium para acceder a esta liga.', 'warning')
        return redirect(url_for('premium.premium'))
    
    # Show only active teams in the list, but keep deleted teams for historical match references if needed
    # Show only active teams in the list, but keep deleted teams for historical match references if needed
    active_teams = Team.query.filter_by(league_id=league_id, is_deleted=False).all()
    # Scheduling Teams (Exclude Hidden)
    scheduling_teams = [t for t in active_teams if not t.is_hidden]
    all_teams = Team.query.filter_by(league_id=league_id).all() # Need all for matches history lookup
    
    standings = calculate_standings(league_id)

    # Form for editing league settings (embedded)
    form = LeagueForm(obj=league)
    
    # Update Form Choices to use scheduling_teams
    # Removed incorrect form fields assignments as LeagueForm does not have home_team/away_team
    
    # Matches Paging
    page = request.args.get('page', 1, type=int)
    matches_pagination = Match.query.filter(
        Match.league_id == league_id,
        or_(Match.stage == 'regular', Match.stage == None, Match.stage == '')
    ).order_by(Match.match_date.desc()).paginate(page=page, per_page=30, error_out=False)
    
    matches = matches_pagination.items 

    # Matrix View Data (Multi-Round)
    # Use scheduling_teams for Matrix
    num_vueltas = league.num_vueltas if (league.num_vueltas and league.owner.is_active_premium) else 1
    
    # helper to init a blank matrix
    def init_matrix():
        m = {}
        for home in scheduling_teams:
            m[home.id] = {}
            for away in scheduling_teams:
                if home.id == away.id:
                     m[home.id][away.id] = {'status': 'cnt_play'} 
                else:
                     m[home.id][away.id] = {'status': 'empty', 'home_id': home.id, 'away_id': away.id}
        return m

    # Initialize matrices for each round
    round_matrices = {r: init_matrix() for r in range(1, num_vueltas + 1)}

    # Inject Round Number into all empty cells
    for r in round_matrices:
        for h in round_matrices[r]:
            for a in round_matrices[r][h]:
                round_matrices[r][h][a]['round'] = r

    # Fetch ALL regular matches
    all_regular_matches = Match.query.filter(
        Match.league_id == league_id,
        or_(Match.stage == 'regular', Match.stage == None, Match.stage == '')
    ).order_by(Match.match_date).all()
    
    # Group matches by pair to assign rounds
    # pair key: sorted tuple of ids
    matches_by_pair = {}
    
    for m in all_regular_matches:
        pair = tuple(sorted([m.home_team_id, m.away_team_id]))
        if pair not in matches_by_pair:
            matches_by_pair[pair] = []
        matches_by_pair[pair].append(m)
        
    # Group matches by date for the new "Dates" view
    matches_by_date = OrderedDict()
    # Sort all_regular_matches descending by date 
    sorted_matches = sorted(all_regular_matches, key=lambda x: x.match_date, reverse=True)
    
    for m in sorted_matches:
        date_key = m.match_date.date()
        if date_key not in matches_by_date:
            matches_by_date[date_key] = []
        matches_by_date[date_key].append(m)

    # Translation map for Mexican/Spanish months
    spanish_months = {
        1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril',
        5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto',
        9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
    }
    spanish_months_short = {
        1: 'ENE', 2: 'FEB', 3: 'MAR', 4: 'ABR',
        5: 'MAY', 6: 'JUN', 7: 'JUL', 8: 'AGO',
        9: 'SEP', 10: 'OCT', 11: 'NOV', 12: 'DIC'
    }
        
    # Assign matches to appropriate matrix
    for pair, matches in matches_by_pair.items():
        for i, m in enumerate(matches):
            round_num = i + 1
            if round_num <= num_vueltas:
                target_matrix = round_matrices[round_num]
                
                # Check if cell exists (in case team was hidden/deleted but match exists)
                if m.home_team_id in target_matrix and m.away_team_id in target_matrix[m.home_team_id]:
                    # Populate Actual
                    target_matrix[m.home_team_id][m.away_team_id] = {
                        'status': 'scheduled',
                        'match': {
                            'id': m.id,
                            'home_score': m.home_score,
                            'away_score': m.away_score,
                            'match_date_iso': m.match_date.isoformat(),
                            'match_date_display': m.match_date.strftime('%d-%b'),
                            'match_time_display': m.match_date.strftime('%I:%M %p'),
                            'court_id': m.court_id,
                            'is_completed': m.is_completed,
                            'shutdown_winner_id': m.shutdown_winner_id,
                            'is_practice': m.is_practice
                        },
                        'home_id': m.home_team_id,
                        'away_id': m.away_team_id
                    }
                    if m.is_completed:
                        target_matrix[m.home_team_id][m.away_team_id]['status'] = 'completed'
                        
                # Check Mirror
                if m.away_team_id in target_matrix and m.home_team_id in target_matrix[m.away_team_id]:
                    symmetric_cell = target_matrix[m.away_team_id][m.home_team_id]
                    if symmetric_cell['status'] == 'empty':
                         target_matrix[m.away_team_id][m.home_team_id] = {
                             'status': 'scheduled',
                             'match': {
                                 'id': m.id,
                                 'home_score': m.away_score, # Swapped
                                 'away_score': m.home_score, # Swapped
                                 'match_date_iso': m.match_date.isoformat(),
                                 'match_date_display': m.match_date.strftime('%d-%b'),
                                 'match_time_display': m.match_date.strftime('%I:%M %p'),
                                 'court_id': m.court_id,
                                 'is_completed': m.is_completed,
                                 'shutdown_winner_id': m.shutdown_winner_id,
                                 'is_practice': m.is_practice
                             },
                             'home_id': m.away_team_id,
                             'away_id': m.home_team_id
                         }
                         if m.is_completed:
                              target_matrix[m.away_team_id][m.home_team_id]['status'] = 'completed'

    playoff_matches = {
        'repechaje': Match.query.filter_by(league_id=league_id, stage='repechaje').all(),
        'round_of_16': Match.query.filter_by(league_id=league_id, stage='round_of_16').all(),
        'quarterfinal': Match.query.filter_by(league_id=league_id, stage='quarterfinal').all(),
        'semifinal': Match.query.filter_by(league_id=league_id, stage='semifinal').all(),
        'tercer_lugar': Match.query.filter_by(league_id=league_id, stage='tercer_lugar').all(),
        'final': Match.query.filter_by(league_id=league_id, stage='final').all()
    }
    stages_order = ['repechaje', 'round_of_16', 'quarterfinal', 'semifinal', 'tercer_lugar', 'final']
    has_playoffs = any(len(m) > 0 for m in playoff_matches.values())
    
    teams_dict = {t.id: t for t in all_teams}
    
    # Teams Data for JS (Matrix View) use scheduling_teams
    teams_js = {t.id: {'name': t.name, 'shield_url': t.shield_url} for t in scheduling_teams}
    
    # Pass players by team for JS dropdown
    players_by_team = {}
    for team in active_teams:
        players = Player.query.filter_by(team_id=team.id).order_by(Player.name).all()
        players_by_team[team.id] = [{'id': p.id, 'name': p.name, 'photo_url': p.photo_url, 'number': p.number} for p in players]
    
    def find_player_number(team_id, player_name):
        norm_stat_name = normalize_name(player_name)
        if team_id in players_by_team:
            for p_data in players_by_team[team_id]:
                if normalize_name(p_data['name']) == norm_stat_name:
                    return p_data['number']
        return None

    # Get Season Stats
    top_scorers = SeasonStat.query.filter_by(league_id=league_id, stat_type='goals').order_by(SeasonStat.value.desc()).all()
    for stat in top_scorers:
        num = find_player_number(stat.team_id, stat.player_name)
        stat.player_number = f"#{num}" if num else ""
        
    top_goalkeepers = SeasonStat.query.filter_by(league_id=league_id, stat_type='conceded').order_by(SeasonStat.value.asc()).all()
    for stat in top_goalkeepers:
        num = find_player_number(stat.team_id, stat.player_name)
        stat.player_number = f"#{num}" if num else ""
    
    # Dashboard Data
    recent_matches = Match.query.filter(
        Match.league_id == league_id,
        Match.is_completed == True
    ).order_by(Match.match_date.desc()).limit(3).all()

    upcoming_matches = Match.query.filter(
        Match.league_id == league_id,
        Match.is_completed == False
    ).order_by(Match.match_date).limit(3).all()

    # Form for adding stats (Owner Only)
    stat_form = StatForm()
    if current_user.role == 'owner' or current_user.role == 'admin':
        stat_form.team_id.choices = [(t.id, t.name) for t in active_teams]
        
    # Pass teams_history for Matrix Modal UI
    teams_history = {}
    all_completed_history = Match.query.filter_by(league_id=league_id, is_completed=True, is_practice=False).order_by(Match.match_date.asc()).all()
    for m in all_completed_history:
        if m.home_team_id not in teams_history:
            teams_history[m.home_team_id] = {}
        if m.away_team_id not in teams_history[m.home_team_id]:
            teams_history[m.home_team_id][m.away_team_id] = {'count': 0, 'last_date': None, 'last_time': None, 'last_court_name': None}
            
        if m.away_team_id not in teams_history:
            teams_history[m.away_team_id] = {}
        if m.home_team_id not in teams_history[m.away_team_id]:
            teams_history[m.away_team_id][m.home_team_id] = {'count': 0, 'last_date': None, 'last_time': None, 'last_court_name': None}

        teams_history[m.home_team_id][m.away_team_id]['count'] += 1
        teams_history[m.away_team_id][m.home_team_id]['count'] += 1
        
        date_str = m.match_date.strftime('%Y-%m-%d') if m.match_date else None
        time_str = m.match_date.strftime('%I:%M %p') if m.match_date else None
        court_name = m.court.name if m.court else '-- Sin Cancha --'

        teams_history[m.home_team_id][m.away_team_id]['last_date'] = date_str
        teams_history[m.home_team_id][m.away_team_id]['last_time'] = time_str
        teams_history[m.home_team_id][m.away_team_id]['last_court_name'] = court_name

        teams_history[m.away_team_id][m.home_team_id]['last_date'] = date_str
        teams_history[m.away_team_id][m.home_team_id]['last_time'] = time_str
        teams_history[m.away_team_id][m.home_team_id]['last_court_name'] = court_name
    
    from sqlalchemy import func
    current_match_round = db.session.query(func.max(Match.match_round)).filter(
        Match.league_id == league_id,
        or_(Match.stage == 'regular', Match.stage == None, Match.stage == '')
    ).scalar() or 0

    teams_rests = calculate_team_rests(league_id)

    return render_template('league_detail.html', 
                          league=league, 
                          teams=active_teams,
                          teams_rests=teams_rests,
                          teams_last_courts=calculate_team_last_courts(league_id),
                          courts=league.courts[:1] if not league.owner.is_active_premium else league.courts,
                          standings=standings,
                          matches=matches,
                          current_match_round=current_match_round,
                          round_matrices=round_matrices,
                          num_vueltas=num_vueltas,
                          playoff_matches=playoff_matches,
                          has_playoffs=has_playoffs,
                          teams_dict=teams_dict,
                          top_scorers=top_scorers,
                          top_goalkeepers=top_goalkeepers,
                          recent_matches=recent_matches,
                          upcoming_matches=upcoming_matches,
                          players_by_team=players_by_team,
                          stat_form=stat_form,
                          matches_pagination=matches_pagination,
                          teams_js=teams_js,
                          teams_history=teams_history,
                          scheduling_teams=scheduling_teams,
                          matches_by_date=matches_by_date,
                          spanish_months=spanish_months,
                          spanish_months_short=spanish_months_short,
                          form=form)


@league_bp.route('/leagues/<league_id>/edit', methods=['GET', 'POST'])
@login_required
@owner_required
def edit_league(league_id):
    if current_user.role == 'admin':
        league = League.query.get_or_404(league_id)
    else:
        league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
    
    # Check Access Limit for downgraded users
    from utils.helpers import is_league_accessible
    if not is_league_accessible(current_user.id, league.id):
        flash('Has excedido tu límite de ligas gratuitas. Actualiza a Premium para gestionar esta liga.', 'warning')
        return redirect(url_for('premium.premium'))

    form = LeagueForm(obj=league)
    
    if form.validate_on_submit():
        league.name = form.name.data
        
        # Premium/Restricted Features: Max Teams, Points, Visuals
        if current_user.is_active_premium:
            league.max_teams = form.max_teams.data
            league.win_points = form.win_points.data
            league.draw_points = form.draw_points.data
            league.num_vueltas = form.num_vueltas.data
            league.show_stats = form.show_stats.data
            league.logo_url = form.logo_url.data
            league.slogan = form.slogan.data
            league.credential_color = form.credential_color.data
            league.show_team_logos = form.show_team_logos.data
            
            # Additional Personalization
            league.highlight_standings = form.highlight_standings.data
            league.highlight_start = form.highlight_start.data
            league.highlight_end = form.highlight_end.data
            league.highlight_color = form.highlight_color.data
            league.report_date_color = form.report_date_color.data
            league.report_date_size = form.report_date_size.data
            league.custom_color_active = form.custom_color_active.data
            league.custom_name_color = form.custom_name_color.data
            league.credential_phrase = form.credential_phrase.data
            league.show_matchday_in_report = form.show_matchday_in_report.data
            
            if current_user.can_custom_role_style:
                style = form.custom_role_style.data
                if style in ['mint', 'blackOrange', 'orangeEmerald', 'emerald', 'cyberpunk', 'maroon'] or not style:
                    league.custom_role_style = style if style else None

            league.enable_shutdown_tiebreaker = form.enable_shutdown_tiebreaker.data
            league.allow_captains_add_players = form.allow_captains_add_players.data
            league.show_player_registration_date = form.show_player_registration_date.data
            league.enable_player_limit = form.enable_player_limit.data
            league.max_players_per_team = form.max_players_per_team.data
            league.show_rest_in_match = form.show_rest_in_match.data
            league.show_last_court_in_match = form.show_last_court_in_match.data

        db.session.commit()
        flash('Liga actualizada.', 'success')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='settings'))
    
    return render_template('league_form.html', form=form, title='Editar Liga', league=league)


@league_bp.route('/leagues/<league_id>/delete', methods=['POST'])
@login_required
@owner_required
def delete_league(league_id):
    if current_user.role == 'admin':
        league = League.query.get_or_404(league_id)
    else:
        league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
    
    # Check Access Limit for downgraded users
    from utils.helpers import is_league_accessible
    if not is_league_accessible(current_user.id, league.id):
        flash('Has excedido tu límite de ligas gratuitas. Actualiza a Premium para eliminar esta liga.', 'warning')
        return redirect(url_for('premium.premium'))
    # Archive finances before deleting
    from utils.helpers import archive_league_finances
    archive_league_finances(league)

    db.session.delete(league)
    db.session.commit()
    flash('Liga eliminada.', 'success')
    return redirect(url_for('main.dashboard'))


@league_bp.route('/leagues/<league_id>/courts', methods=['POST'])
@login_required
@owner_required
@premium_required
def add_court(league_id):
    league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
    
    # Check Access Limit for downgraded users
    from utils.helpers import is_league_accessible
    if not is_league_accessible(current_user.id, league.id):
        flash('Has excedido tu límite de ligas gratuitas.', 'warning')
        return redirect(url_for('premium.premium'))
    
    # Check limit (premium only, max 3)
    court_count = Court.query.filter_by(league_id=league_id).count()
    if court_count >= 3:
        flash('Máximo 3 canchas permitidas.', 'warning')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='settings'))
    
    court_name = request.form.get('court_name')
    if not court_name or len(court_name.strip()) == 0:
        flash('El nombre de la cancha es requerido.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id, _anchor='settings'))
        
    court = Court(name=court_name, league_id=league_id)
    if current_user.is_active_premium:
        court.color = request.form.get('court_color', '#22d3ee')
        court.alignment = request.form.get('court_alignment', 'left')
    db.session.add(court)
    db.session.commit()
    
    flash('Cancha agregada exitosamente.', 'success')
    return redirect(url_for('league.league_detail', league_id=league_id, _anchor='settings'))


@league_bp.route('/courts/<court_id>/update', methods=['POST'])
@login_required
@owner_required
def update_court(court_id):
    court = Court.query.get_or_404(court_id)
    # Check ownership through league
    league = League.query.filter_by(id=court.league_id, user_id=current_user.id).first_or_404()
    
    new_name = request.form.get('court_name')
    if not new_name or len(new_name.strip()) == 0:
        flash('El nombre de la cancha es requerido.', 'danger')
    else:
        court.name = new_name
        if current_user.is_active_premium:
            court.color = request.form.get('court_color', '#22d3ee')
            court.alignment = request.form.get('court_alignment', 'left')
        db.session.commit()
        flash('Nombre de cancha actualizado.', 'success')
        
    return redirect(url_for('league.league_detail', league_id=league.id, _anchor='settings'))


@league_bp.route('/courts/<court_id>/delete', methods=['POST'])
@login_required
@owner_required
def delete_court(court_id):
    court = Court.query.get_or_404(court_id)
    # Check ownership through league
    league = League.query.filter_by(id=court.league_id, user_id=current_user.id).first_or_404()
    
    # Check if last court
    court_count = Court.query.filter_by(league_id=league.id).count()
    if court_count <= 1:
        flash('No puedes eliminar la última cancha.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league.id, _anchor='settings'))
    
    # Check if matches assigned
    match_count = Match.query.filter_by(court_id=court.id).count()
    if match_count > 0:
        flash('No puedes eliminar una cancha con partidos asignados.', 'warning')
        return redirect(url_for('league.league_detail', league_id=league.id, _anchor='settings'))
        
    db.session.delete(court)
    db.session.commit()
    flash('Cancha eliminada.', 'success')
    return redirect(url_for('league.league_detail', league_id=league.id, _anchor='settings'))


@league_bp.route('/leagues/<league_id>/share', methods=['GET', 'POST'])
@login_required
@owner_required
def generate_share_report(league_id):
    league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()
    
    # Get form data - Checkboxes send their value (e.g., 'on') only if checked. 
    # If unchecked, they are missing from request.values.
    # We check for presence (is not None) to handle 'on', 'true', etc.
    include_standings = request.values.get('include_standings') is not None
    include_recent = request.values.get('include_recent') is not None
    date_start_str = request.values.get('date_start')
    date_end_str = request.values.get('date_end')
    recent_matchday = request.values.get('recent_matchday')
    include_upcoming = request.values.get('include_upcoming') is not None
    upcoming_date_start_str = request.values.get('upcoming_date_start')
    upcoming_date_end_str = request.values.get('upcoming_date_end')
    upcoming_matchday = request.values.get('upcoming_matchday')
    include_current_matchday = request.values.get('include_current_matchday') is not None
    current_matchday_title = request.values.get('current_matchday_title', '').strip() if include_current_matchday else None
    include_scorers = request.values.get('include_scorers') is not None
    include_keepers = request.values.get('include_keepers') is not None
    report_note = request.values.get('report_note')
    
    # Enforce Premium for Note
    if report_note and not league.owner.is_active_premium:
        report_note = None
    
    # Data containers
    standings = []
    recent_matches = []
    upcoming_matches = []
    top_scorers = []
    top_goalkeepers = []
    teams_dict = {}
    
    # Needs teams anyway for matches dict
    teams = Team.query.filter_by(league_id=league_id).all()
    teams_dict = {t.id: t for t in teams}

    if include_standings:
        standings = calculate_standings(league_id)
        
    if include_recent:
        query = Match.query.filter(
            Match.league_id == league_id,
            Match.is_completed == True
        )
        
        # Apply Date Filter if provided
        if date_start_str:
            try:
                date_start = datetime.strptime(date_start_str, '%Y-%m-%d')
                query = query.filter(Match.match_date >= date_start)
            except ValueError:
                pass
                
        if date_end_str:
            try:
                # Add 1 day to end date to include the full day
                date_end = datetime.strptime(date_end_str, '%Y-%m-%d')
                # Adjust for simple date compare if using datetime
                query = query.filter(Match.match_date <= date_end.replace(hour=23, minute=59))
            except ValueError:
                pass
                
        recent_matches = query.order_by(Match.match_date.desc()).all()
        for m in recent_matches:
            m.match_date_display = m.match_date.strftime('%d/%m')
            m.match_time_display = m.match_date.strftime('%I:%M %p')
        
    if include_upcoming:
        query_upcoming = Match.query.filter(
            Match.league_id == league_id,
            Match.is_completed == False
        )
        
        has_upcoming_date_filter = False
        if upcoming_date_start_str:
            try:
                date_start_upc = datetime.strptime(upcoming_date_start_str, '%Y-%m-%d')
                query_upcoming = query_upcoming.filter(Match.match_date >= date_start_upc)
                has_upcoming_date_filter = True
            except ValueError:
                pass
                
        if upcoming_date_end_str:
            try:
                date_end_upc = datetime.strptime(upcoming_date_end_str, '%Y-%m-%d')
                query_upcoming = query_upcoming.filter(Match.match_date <= date_end_upc.replace(hour=23, minute=59))
                has_upcoming_date_filter = True
            except ValueError:
                pass

        query_upcoming = query_upcoming.order_by(Match.match_date.asc())
        
        if not has_upcoming_date_filter:
            upcoming_matches = query_upcoming.limit(20).all() # Increased limit for more flexibility
        else:
            upcoming_matches = query_upcoming.all()

        for m in upcoming_matches:
            m.match_date_display = m.match_date.strftime('%d/%m')
            m.match_time_display = m.match_date.strftime('%I:%M %p')

    # Group upcoming matches by court
    matches_by_court = {}
    if upcoming_matches:
        is_premium = league.owner.is_active_premium
        for match in upcoming_matches:
            # Use court name if exists, else "Cancha Principal" or similar fallback
            # If not premium, force all matches to the first court for report grouping
            if not is_premium:
                court_name = league.courts[0].name if league.courts else "Cancha Principal"
            else:
                court_name = match.court.name if match.court else "Cancha Principal"
                
            if court_name not in matches_by_court:
                matches_by_court[court_name] = []
            matches_by_court[court_name].append(match)

    # Determine resting teams for upcoming matches
    upcoming_resting_by_date = OrderedDict()
    if include_upcoming and upcoming_matches:
        scheduling_teams = [t for t in teams if not t.is_deleted and not t.is_hidden]
        
        matches_per_date = OrderedDict()
        for m in sorted(upcoming_matches, key=lambda x: x.match_date):
            d = m.match_date.date()
            if d not in matches_per_date:
                matches_per_date[d] = []
            matches_per_date[d].append(m)
            
        spanish_days = {
            0: 'Lunes', 1: 'Martes', 2: 'Miércoles', 3: 'Jueves',
            4: 'Viernes', 5: 'Sábado', 6: 'Domingo'
        }
        spanish_months = {
            1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril',
            5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto',
            9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
        }
        
        for d, day_m_list in matches_per_date.items():
            all_matches_on_d = Match.query.filter(
                Match.league_id == league_id,
                func.date(Match.match_date) == d
            ).all()
            played_ids = {m.home_team_id for m in all_matches_on_d} | {m.away_team_id for m in all_matches_on_d}
            rested = [t for t in scheduling_teams if t.id not in played_ids]
            if rested:
                day_name = spanish_days.get(d.weekday(), '')
                month_name = spanish_months.get(d.month, '')
                date_label = f"{day_name} {d.day} de {month_name}"
                upcoming_resting_by_date[date_label] = rested

    if include_scorers:
        top_scorers = SeasonStat.query.filter_by(league_id=league_id, stat_type='goals').order_by(SeasonStat.value.desc()).limit(5).all()
        for stat in top_scorers:
            stat.team_initials = stat.team.name[:3].upper() if stat.team else "???"
            # Attempt to find player number robustly
            num = None
            players = Player.query.filter_by(team_id=stat.team_id).all()
            norm_name = normalize_name(stat.player_name)
            for p in players:
                if normalize_name(p.name) == norm_name:
                    num = p.number
                    break
            stat.player_number = f"#{num}" if num else ""
        
    if include_keepers:
        top_goalkeepers = SeasonStat.query.filter_by(league_id=league_id, stat_type='conceded').order_by(SeasonStat.value.asc()).limit(5).all()
        for stat in top_goalkeepers:
            stat.team_initials = stat.team.name[:3].upper() if stat.team else "???"
            # Attempt to find player number robustly
            num = None
            players = Player.query.filter_by(team_id=stat.team_id).all()
            norm_name = normalize_name(stat.player_name)
            for p in players:
                if normalize_name(p.name) == norm_name:
                    num = p.number
                    break
            stat.player_number = f"#{num}" if num else ""
        
    is_premium = league.owner.is_active_premium
    today_str = datetime.now().strftime('%d/%m/%Y')
    return render_template('share_report.html',
                          league=league,
                          is_premium=is_premium,
                          teams_dict=teams_dict,
                          standings=standings,
                          recent_matches=recent_matches,
                          upcoming_matches=upcoming_matches,
                          matches_by_court=matches_by_court,
                          upcoming_resting_by_date=upcoming_resting_by_date,
                          top_scorers=top_scorers,
                          top_goalkeepers=top_goalkeepers,
                          include_standings=include_standings,
                          include_recent=include_recent,
                          include_upcoming=include_upcoming,
                          recent_matchday=recent_matchday,
                          upcoming_matchday=upcoming_matchday,
                          current_matchday_title=current_matchday_title,
                          include_scorers=include_scorers,
                          include_keepers=include_keepers,
                          date_start=date_start_str if date_start_str else 'Inicio',
                          date_end=date_end_str if date_end_str else 'Actualidad',
                          report_note=report_note,
                          today=today_str)


@league_bp.route('/leagues/<league_id>/modify_points', methods=['POST'])
@login_required
@owner_required
def modify_team_points(league_id):
    if current_user.role == 'admin':
        league = League.query.get_or_404(league_id)
    else:
        league = League.query.filter_by(id=league_id, user_id=current_user.id).first_or_404()

    team_id = request.form.get('team_id')
    action = request.form.get('action', 'add')  # 'add' or 'subtract'
    try:
        points = int(request.form.get('points', 0))
    except (ValueError, TypeError):
        flash('Cantidad de puntos inválida.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id))

    if points < 0:
        flash('El valor de puntos debe ser positivo.', 'danger')
        return redirect(url_for('league.league_detail', league_id=league_id))

    team = Team.query.filter_by(id=team_id, league_id=league_id, is_deleted=False, is_hidden=False).first_or_404()

    if action == 'subtract':
        team.manual_points_modifier = (team.manual_points_modifier or 0) - points
    else:
        team.manual_points_modifier = (team.manual_points_modifier or 0) + points

    db.session.commit()
    flash(f'Puntos de {team.name} {"sumados" if action == "add" else "restados"} correctamente.', 'success')
    return redirect(url_for('league.league_detail', league_id=league_id))


@league_bp.route('/proxy-image')
def proxy_image():
    url = request.args.get('url')
    if not url:
        return "URL required", 400
    
    try:
        # User Agent to avoid being blocked by some servers
        headers = {'User-Agent': 'Mozilla/5.0'}
        req = requests.get(url, stream=True, timeout=10, headers=headers)
        
        resp = Response(stream_with_context(req.iter_content(chunk_size=1024)),
                        content_type=req.headers.get('content-type'))
        # Add CORS headers just in case
        resp.headers['Access-Control-Allow-Origin'] = '*'
        return resp
    except Exception as e:
        print(f"Proxy Error: {e}")
        return str(e), 500

@league_bp.route('/leagues/reorder', methods=['POST'])
@login_required
@owner_required
def reorder_leagues():
    try:
        data = request.get_json()
        if not data or 'league_ids' not in data:
            return {'success': False, 'error': 'Invalid data'}, 400
            
        league_ids = data['league_ids']
        
        # Verify ownership of all leagues and update their display_order
        for index, l_id in enumerate(league_ids):
            league = League.query.filter_by(id=l_id, user_id=current_user.id).first()
            if league:
                league.display_order = index
                
        db.session.commit()
        return {'success': True}
    except Exception as e:
        db.session.rollback()
        return {'success': False, 'error': str(e)}, 500
