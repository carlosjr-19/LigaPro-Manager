document.addEventListener('DOMContentLoaded', function () {
    const teamSelects = document.querySelectorAll('.team-select');

    teamSelects.forEach(select => {
        select.addEventListener('change', function () {
            const teamId = this.value;
            const targetId = this.dataset.target;
            const playerSelect = document.getElementById(targetId);

            if (playerSelect) {
                playerSelect.innerHTML = '<option value="">Seleccionar Jugador</option>';

                if (teamId && window.playersByTeam && window.playersByTeam[teamId]) {
                    window.playersByTeam[teamId].forEach(player => {
                        const option = document.createElement('option');
                        option.value = player.id; // Send ID to ligapro_manager
                        if (player.number != null && player.number !== '') {
                            option.textContent = `${player.name} #${player.number}`;
                        } else {
                            option.textContent = player.name;
                        }
                        playerSelect.appendChild(option);
                    });
                }
            }
        });
    });

    // Initialize tab from URL hash on load
    if (window.location.hash) {
        const tab = window.location.hash.substring(1);
        if (document.getElementById(tab)) {
            showTab(tab);
        }
    }

    // Restore match/playoff preference on load
    const pref = localStorage.getItem('matchView');
    if (pref) {
        toggleMatchView(pref);
    }

    const playoffPref = localStorage.getItem('playoffView');
    if (playoffPref) {
        togglePlayoffView(playoffPref);
    }

    // Toggle highlight settings visibility
    const highlightToggle = document.getElementById('toggle-highlight');
    if (highlightToggle) {
        highlightToggle.addEventListener('change', function () {
            const box = document.getElementById('highlight-settings-box');
            if (this.checked) {
                box.classList.remove('hidden');
            } else {
                box.classList.add('hidden');
            }
        });
    }

    // Toggle custom color settings visibility
    const customColorToggle = document.getElementById('toggle-custom-color');
    if (customColorToggle) {
        customColorToggle.addEventListener('change', function () {
            const box = document.getElementById('custom-color-box');
            if (this.checked) {
                box.classList.remove('hidden');
            } else {
                box.classList.add('hidden');
            }
        });
    }

    // Toggle player limit visibility
    const playerLimitToggle = document.getElementById('toggle-player-limit');
    if (playerLimitToggle) {
        playerLimitToggle.addEventListener('change', function () {
            const box = document.getElementById('player-limit-box');
            if (this.checked) {
                box.classList.remove('hidden');
            } else {
                box.classList.add('hidden');
            }
        });
    }

    // Validate highlight range
    const hStart = document.getElementById('h-start');
    const hEnd = document.getElementById('h-end');

    if (hStart && hEnd) {
        function validateRange() {
            let start = parseInt(hStart.value);
            let end = parseInt(hEnd.value);

            // Limit checks can be done locally or in backend.
            if (start > end) {
                hStart.value = end;
            }
            if (start < 1) hStart.value = 1;
        }

        hStart.addEventListener('change', validateRange);
        hEnd.addEventListener('change', validateRange);
    }

    // Wire up Delete Button for Matrix
    const btnDeleteMatrix = document.getElementById('btn-delete-matrix-match');
    if (btnDeleteMatrix) {
        btnDeleteMatrix.addEventListener('click', function () {
            const matchId = document.getElementById('matrix_match_id').value;
            if (matchId) {
                document.getElementById('delete_matrix_match_id').value = matchId;
                document.getElementById('deleteMatrixForm').submit();
            }
        });
    }

    // Global Form Submission Loader
    const loadingOverlay = document.getElementById('loadingOverlay');
    if (loadingOverlay) {
        document.querySelectorAll('form').forEach(form => {
            // Skip forms that open in new tabs (like some reports)
            if (form.target === '_blank') return;

            form.addEventListener('submit', function() {
                // For forms with "confirm", only show if they confirmed
                // Some forms use inline "onsubmit", we need to be careful
                // But usually, if we reach this listener, the submission is starting.
                loadingOverlay.classList.remove('hidden');
                loadingOverlay.classList.add('flex');
            });
        });
    }

    // Modal matrix scores match tiebreaker dynamic logic
    const matrixHomeInput = document.getElementById('matrix_home_score');
    const matrixAwayInput = document.getElementById('matrix_away_score');
    const matrixShutdownSection = document.getElementById('matrix_shutdown_section');
    const matrixRadios = document.querySelectorAll('input[name="shutdown_winner_id"]');

    function toggleMatrixShutdownSection() {
        if (!matrixShutdownSection) return;
        const homeScore = matrixHomeInput.value;
        const awayScore = matrixAwayInput.value;
        
        if (homeScore !== '' && awayScore !== '' && homeScore === awayScore) {
            matrixShutdownSection.classList.remove('hidden');
        } else {
            matrixShutdownSection.classList.add('hidden');
            matrixRadios.forEach(radio => radio.checked = false);
        }
    }

    if (matrixHomeInput && matrixAwayInput && matrixShutdownSection) {
        matrixHomeInput.addEventListener('input', toggleMatrixShutdownSection);
        matrixAwayInput.addEventListener('input', toggleMatrixShutdownSection);
    }
});

function showTab(tabId) {
    // Hide all tab contents
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });

    // Show selected tab content
    const selectedContent = document.getElementById(tabId);
    if (selectedContent) {
        selectedContent.classList.add('active');
    }

    // Reset all tab buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });

    // Activate selected tab button
    const activeBtn = document.querySelector(`.tab-btn[data-tab="${tabId}"]`);
    if (activeBtn) {
        activeBtn.classList.add('active');
    }

    // Update URL hash without jumping
    history.pushState(null, null, `#${tabId}`);

    // Toggle header buttons based on active tab
    const btnModificar = document.getElementById('btn-modificar-puntajes');
    const btnAnadir = document.getElementById('btn-anadir-equipo');
    if (btnModificar && btnAnadir) {
        if (tabId === 'panel') {
            btnModificar.classList.remove('hidden');
            btnAnadir.classList.add('hidden');
        } else {
            btnModificar.classList.add('hidden');
            btnAnadir.classList.remove('hidden');
        }
    }
}

function togglePlayoffView(view) {
    const listView = document.getElementById('playoff-list-view');
    const bracketView = document.getElementById('playoff-bracket-view');
    const btnList = document.getElementById('btn-playoff-list');
    const btnBracket = document.getElementById('btn-playoff-bracket');

    if (!listView || !bracketView) return;

    // Reset
    listView.classList.add('hidden');
    bracketView.classList.add('hidden');
    btnList.classList.remove('bg-primary', 'text-white', 'shadow-lg', 'shadow-primary/20');
    btnList.classList.add('text-white/60', 'hover:text-white');
    btnBracket.classList.remove('bg-primary', 'text-white', 'shadow-lg', 'shadow-primary/20');
    btnBracket.classList.add('text-white/60', 'hover:text-white');

    if (view === 'list') {
        listView.classList.remove('hidden');
        btnList.classList.add('bg-primary', 'text-white', 'shadow-lg', 'shadow-primary/20');
        btnList.classList.remove('text-white/60', 'hover:text-white');
    } else {
        bracketView.classList.remove('hidden');
        btnBracket.classList.add('bg-primary', 'text-white', 'shadow-lg', 'shadow-primary/20');
        btnBracket.classList.remove('text-white/60', 'hover:text-white');
    }

    localStorage.setItem('playoffView', view);
}

// Note: openShareModal, closeShareModal, toggleDateInputs, toggleUpcomingDateInputs removed from here
// as they are already defined in share_modal.js and included via share_modal_fragment.html.

function toggleMatchView(view) {
    const listView = document.getElementById('matches-list-view');
    const matrixView = document.getElementById('matches-matrix-view');
    const datesView = document.getElementById('matches-dates-view');
    const btnList = document.getElementById('btn-view-list');
    const btnMatrix = document.getElementById('btn-view-matrix');
    const btnDates = document.getElementById('btn-view-dates');

    // Reset all views
    listView.classList.add('hidden');
    matrixView.classList.add('hidden');
    datesView.classList.add('hidden');

    // Reset all buttons
    [btnList, btnMatrix, btnDates].forEach(btn => {
        if (btn) {
            btn.classList.remove('bg-primary', 'text-white');
            btn.classList.add('text-white/60', 'hover:text-white');
        }
    });

    if (view === 'list') {
        listView.classList.remove('hidden');
        btnList.classList.remove('text-white/60', 'hover:text-white');
        btnList.classList.add('bg-primary', 'text-white');
    } else if (view === 'matrix') {
        matrixView.classList.remove('hidden');
        btnMatrix.classList.remove('text-white/60', 'hover:text-white');
        btnMatrix.classList.add('bg-primary', 'text-white');
    } else if (view === 'dates') {
        datesView.classList.remove('hidden');
        btnDates.classList.remove('text-white/60', 'hover:text-white');
        btnDates.classList.add('bg-primary', 'text-white');
    }

    // Save preference
    localStorage.setItem('matchView', view);
}

function toggleDateCollapse(id) {
    const el = document.getElementById(id);
    const icon = document.getElementById('icon-' + id);
    if (el.classList.contains('hidden')) {
        el.classList.remove('hidden');
        icon.classList.add('rotate-180');
    } else {
        el.classList.add('hidden');
        icon.classList.remove('rotate-180');
    }
}

function openMatrixModal(cellData) {
    const modal = document.getElementById('matrixMatchModal');
    const home = window.teamsData[cellData.home_id];
    const away = window.teamsData[cellData.away_id];

    // Populate Header
    document.getElementById('matrix_home_name').textContent = home.name;
    document.getElementById('matrix_away_name').textContent = away.name;

    const homeRestEl = document.getElementById('matrix_home_rest');
    const awayRestEl = document.getElementById('matrix_away_rest');
    const homeCourtEl = document.getElementById('matrix_home_last_court');
    const awayCourtEl = document.getElementById('matrix_away_last_court');
    const escapeHtml = (text) => {
        const div = document.createElement('div');
        div.textContent = text == null ? '' : String(text);
        return div.innerHTML;
    };
    const renderMatrixLastCourt = (courtData) => {
        if (!courtData || !courtData.court_name) {
            return `<span class="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-medium bg-white/5 text-white/50 border border-white/10" title="Sin cancha previa registrada"><i class="fas fa-map-marker-alt text-[9px]"></i> sin cancha</span>`;
        }
        const courtName = escapeHtml(courtData.court_name);
        const fullDate = courtData.date_text ? escapeHtml(courtData.date_text) : '';
        const shortDate = courtData.date_short ? escapeHtml(courtData.date_short) : '';
        const tooltip = fullDate
            ? `Jugó por última vez en la cancha ${courtName}, el ${fullDate}`
            : `Jugó por última vez en la cancha ${courtName}`;
        const dateBadge = shortDate ? ` · ${shortDate}` : '';
        const legend = fullDate
            ? `Última cancha: ${courtName} (${fullDate})`
            : `Última cancha: ${courtName}`;
        return `
            <div class="flex flex-col items-center gap-0.5">
                <span class="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-semibold bg-cyan-500/15 text-cyan-300 border border-cyan-500/30" title="${tooltip}">
                    <i class="fas fa-map-marker-alt text-[9px]"></i> ${courtName}${dateBadge}
                </span>
                <span class="text-[10px] font-normal text-white/50 text-center leading-tight">${legend}</span>
            </div>
        `;
    };
    if (homeCourtEl) {
        homeCourtEl.innerHTML = renderMatrixLastCourt(window.teamsLastCourts ? window.teamsLastCourts[cellData.home_id] : null);
    }
    if (awayCourtEl) {
        awayCourtEl.innerHTML = renderMatrixLastCourt(window.teamsLastCourts ? window.teamsLastCourts[cellData.away_id] : null);
    }
    const renderMatrixRest = (restData) => {
        const count = restData ? (restData.count || 0) : 0;
        const dates = restData ? (restData.dates || []) : [];
        const datesStr = dates.length > 0 ? `Fechas: ${dates.join(', ')}` : 'Sin descansos previos';
        if (count === 0) {
            return `<span class="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-medium bg-white/5 text-white/50 border border-white/10" title="${datesStr}"><i class="fas fa-bed text-[9px]"></i> descanso x0</span>`;
        } else {
            return `<span class="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-semibold bg-amber-500/15 text-amber-300 border border-amber-500/30" title="${datesStr}"><i class="fas fa-bed text-[9px]"></i> descanso x${count}</span>`;
        }
    };
    if (homeRestEl) {
        homeRestEl.innerHTML = renderMatrixRest(window.teamsRests ? window.teamsRests[cellData.home_id] : null);
    }
    if (awayRestEl) {
        awayRestEl.innerHTML = renderMatrixRest(window.teamsRests ? window.teamsRests[cellData.away_id] : null);
    }

    const homeShieldEl = document.getElementById('matrix_home_shield');
    const awayShieldEl = document.getElementById('matrix_away_shield');

    if (home.shield_url) {
        homeShieldEl.src = home.shield_url;
        homeShieldEl.classList.remove('hidden');
        if (homeShieldEl.parentElement.querySelector('div')) homeShieldEl.parentElement.querySelector('div').remove();
    } else {
        homeShieldEl.classList.add('hidden');
        // Add placeholder if not exists
        if (!homeShieldEl.parentElement.querySelector('div')) {
            const ph = document.createElement('div');
            ph.className = 'w-12 h-12 bg-white/10 rounded flex items-center justify-center';
            ph.innerHTML = '<i class="fas fa-shield-alt text-white/40"></i>';
            homeShieldEl.parentElement.insertBefore(ph, homeShieldEl);
        }
    }

    if (away.shield_url) {
        awayShieldEl.src = away.shield_url;
        awayShieldEl.classList.remove('hidden');
        if (awayShieldEl.parentElement.querySelector('div')) awayShieldEl.parentElement.querySelector('div').remove();
    } else {
        awayShieldEl.classList.add('hidden');
        if (!awayShieldEl.parentElement.querySelector('div')) {
            const ph = document.createElement('div');
            ph.className = 'w-12 h-12 bg-white/10 rounded flex items-center justify-center';
            ph.innerHTML = '<i class="fas fa-shield-alt text-white/40"></i>';
            awayShieldEl.parentElement.insertBefore(ph, awayShieldEl);
        }
    }

    document.getElementById('matrix_home_team_id').value = cellData.home_id;
    document.getElementById('matrix_away_team_id').value = cellData.away_id;
    document.getElementById('matrix_match_round').value = cellData.round || 1;

    // Check for last encounter
    const alertBox = document.getElementById('matrix_last_match_alert');
    const dateText = document.getElementById('matrix_last_match_date_text');
    
    if (window.teamsHistory && window.teamsHistory[cellData.home_id] && window.teamsHistory[cellData.home_id][cellData.away_id]) {
        const historyData = window.teamsHistory[cellData.home_id][cellData.away_id];
        if (historyData.last_date) {
            // Formatting date for display: YYYY-MM-DD -> DD [mes] YYYY
            const d = new Date(historyData.last_date + 'T12:00:00');
            const options = { day: 'numeric', month: 'short', year: 'numeric' };
            let text = d.toLocaleDateString('es-MX', options);
            if (historyData.last_time && historyData.last_court_name) {
                text += ` - ${historyData.last_time} (${historyData.last_court_name})`;
            }
            dateText.textContent = text;
            alertBox.classList.remove('hidden');
        } else {
            alertBox.classList.add('hidden');
        }
    } else {
        alertBox.classList.add('hidden');
    }

    // Practice Match
    const practiceToggle = document.getElementById('matrix_is_practice');
    if (practiceToggle) {
        practiceToggle.checked = (cellData.match && cellData.match.is_practice) ? true : false;
    }

    const shutdownSection = document.getElementById('matrix_shutdown_section');
    if (shutdownSection) {
        document.getElementById('matrix_shutdown_home_name').textContent = home.name;
        document.getElementById('matrix_shutdown_home_radio').value = cellData.home_id;
        document.getElementById('matrix_shutdown_away_name').textContent = away.name;
        document.getElementById('matrix_shutdown_away_radio').value = cellData.away_id;
        
        document.getElementById('matrix_shutdown_home_radio').checked = false;
        document.getElementById('matrix_shutdown_away_radio').checked = false;
    }

    const deleteBtn = document.getElementById('btn-delete-matrix-match');

    if (cellData.match) {
        // Edit Mode
        document.getElementById('matrix_match_id').value = cellData.match.id;

        // Format Date
        if (cellData.match.match_date_iso) {
            // ISO string is YYYY-MM-DDTHH:MM:SS
            const parts = cellData.match.match_date_iso.split('T');
            if (parts.length > 0) document.getElementById('matrix_match_date').value = parts[0];
            if (parts.length > 1) document.getElementById('matrix_match_time').value = parts[1].substring(0, 5); // HH:MM
        }

        document.getElementById('matrix_court_id').value = cellData.match.court_id || '';
        document.getElementById('matrix_home_score').value = cellData.match.home_score;
        document.getElementById('matrix_away_score').value = cellData.match.away_score;
        
        if (shutdownSection && cellData.match.home_score !== null && cellData.match.home_score === cellData.match.away_score) {
            shutdownSection.classList.remove('hidden');
            if (cellData.match.shutdown_winner_id == cellData.home_id) {
                document.getElementById('matrix_shutdown_home_radio').checked = true;
            } else if (cellData.match.shutdown_winner_id == cellData.away_id) {
                document.getElementById('matrix_shutdown_away_radio').checked = true;
            }
        } else if (shutdownSection) {
            shutdownSection.classList.add('hidden');
        }

        deleteBtn.classList.remove('hidden');
    } else {
        // Create Mode
        document.getElementById('matrix_match_id').value = '';
        document.getElementById('matrix_match_date').value = '';
        document.getElementById('matrix_match_time').value = '';
        document.getElementById('matrix_court_id').value = '';
        document.getElementById('matrix_home_score').value = '';
        document.getElementById('matrix_away_score').value = '';
        
        if (shutdownSection) {
            shutdownSection.classList.add('hidden');
            document.getElementById('matrix_shutdown_home_radio').checked = false;
            document.getElementById('matrix_shutdown_away_radio').checked = false;
        }

        deleteBtn.classList.add('hidden');
    }

    modal.classList.remove('hidden');
    modal.classList.add('flex');
}

function closeMatrixModal() {
    document.getElementById('matrixMatchModal').classList.add('hidden');
    document.getElementById('matrixMatchModal').classList.remove('flex');
}

function showMatrixRound(round) {
    // Hide all rounds
    document.querySelectorAll('.matrix-round-container').forEach(el => el.classList.add('hidden'));

    // Show selected
    const selected = document.getElementById(`matrix-round-${round}`);
    if (selected) selected.classList.remove('hidden');

    // Update buttons
    // Reset all
    const allBtns = document.querySelectorAll('[id^="btn-matrix-round-"]');
    allBtns.forEach(btn => {
        btn.classList.remove('bg-primary', 'text-white');
        btn.classList.add('bg-white/5', 'text-white/60', 'hover:bg-white/10');
    });

    // Activate selected
    const activeBtn = document.getElementById(`btn-matrix-round-${round}`);
    if (activeBtn) {
        activeBtn.classList.remove('bg-white/5', 'text-white/60', 'hover:bg-white/10');
        activeBtn.classList.add('bg-primary', 'text-white');
    }
}
