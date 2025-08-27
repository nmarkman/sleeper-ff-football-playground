class AuctionDraftPlanner {
    constructor() {
        this.players = [];
        this.originalPlayers = []; // Keep original data for restoration
        this.removedPlayers = []; // Track players removed from list (not in roster)
        this.roster = {
            QB: [],
            RB: [],
            WR: [],
            TE: [],
            FLEX: [],
            BENCH: []
        };
        this.startingBudget = 183;
        this.spentBudget = 0;
        this.currentFilter = {
            searchTerm: '',
            positionFilter: '',
            maxPrice: '70'
        };
        this.keepers = [
            { name: 'Kyler Murray', position: 'QB', price: 18, team: 'ARI', tier: 'TIER 3', adp: 8.09, risk: 4.2, up: 7.5 },
            { name: 'Jameson Williams', position: 'WR', price: 9, team: 'DET', tier: 'TIER 8', adp: 15.06, risk: 4.0, up: 4.0 },
            { name: 'De\'Von Achane', position: 'RB', price: 13, team: 'MIA', tier: 'TIER 4', adp: 2.03, risk: 7.2, up: 8.7 }
        ];
        
        this.init();
    }

    async init() {
        await this.loadPlayers();
        // Sort players after loading
        this.players = this.sortPlayers(this.players);
        this.originalPlayers = [...this.players]; // Update original players to sorted version
        this.setupEventListeners();
        this.loadKeepers();
        this.updateBudgetDisplay();
        this.renderPlayers();
        this.updateFilterUI();
    }

    async loadPlayers() {
        try {
            const response = await fetch('auction-players.csv');
            const csvText = await response.text();
            this.players = this.parseCSV(csvText);
            this.originalPlayers = [...this.players]; // Store original data
            console.log(`Loaded ${this.players.length} players`);
        } catch (error) {
            console.error('Error loading players:', error);
            // Fallback to sample data for testing
            this.players = this.getSampleData();
            this.originalPlayers = [...this.players];
        }
    }

    parseCSV(csvText) {
        const lines = csvText.split('\n');
        const headers = lines[0].split(',');
        const players = [];

        for (let i = 1; i < lines.length; i++) {
            if (lines[i].trim()) {
                const values = lines[i].split(',');
                const player = {
                    player_name: values[0],
                    position: values[1],
                    team: values[2],
                    tier: values[3],
                    price: parseInt(values[4]),
                    adp: parseFloat(values[5]),
                    risk: parseFloat(values[6]),
                    up: parseFloat(values[7])
                };
                players.push(player);
            }
        }

        return players;
    }

    getSampleData() {
        return [
            { player_name: 'Lamar Jackson', position: 'QB', team: 'BAL', tier: 'TIER 1', price: 33, adp: 2.11, risk: 3.0, up: 9.3 },
            { player_name: 'Josh Allen', position: 'QB', team: 'BUF', tier: 'TIER 1', price: 34, adp: 2.09, risk: 2.5, up: 9.5 },
            { player_name: 'Bijan Robinson', position: 'RB', team: 'ATL', tier: 'TIER 1', price: 62, adp: 1.03, risk: 2.3, up: 9.3 },
            { player_name: 'Saquon Barkley', position: 'RB', team: 'PHI', tier: 'TIER 1', price: 58, adp: 1.02, risk: 3.0, up: 9.3 },
            { player_name: 'Ja\'Marr Chase', position: 'WR', team: 'CIN', tier: 'TIER 1', price: 56, adp: 1.02, risk: 1.3, up: 9.7 },
            { player_name: 'CeeDee Lamb', position: 'WR', team: 'DAL', tier: 'TIER 2', price: 38, adp: 1.07, risk: 3.2, up: 9.3 },
            { player_name: 'Brock Bowers', position: 'TE', team: 'LV', tier: 'TIER 1', price: 39, adp: 2.08, risk: 1.0, up: 9.3 },
            { player_name: 'Trey McBride', position: 'TE', team: 'ARI', tier: 'TIER 1', price: 30, adp: 3.04, risk: 2.3, up: 9.3 }
        ];
    }

    setupEventListeners() {
        // Budget controls
        document.getElementById('starting-budget').addEventListener('input', (e) => {
            this.startingBudget = parseInt(e.target.value) || 200;
            this.updateBudgetDisplay();
        });

        document.getElementById('reset-btn').addEventListener('click', () => {
            this.resetAll();
        });

        // Player search and filter
        document.getElementById('player-search').addEventListener('input', (e) => {
            this.currentFilter.searchTerm = e.target.value;
            this.filterPlayers();
        });

        document.getElementById('position-filter').addEventListener('change', (e) => {
            this.currentFilter.positionFilter = e.target.value;
            this.filterPlayers();
        });

        document.getElementById('max-price').addEventListener('input', (e) => {
            this.currentFilter.maxPrice = e.target.value;
            this.updateBudgetRangeDisplay();
            this.filterPlayers();
        });

        document.getElementById('clear-filters-btn').addEventListener('click', (e) => {
            this.clearFilters();
        });

        document.getElementById('restore-players-btn').addEventListener('click', (e) => {
            this.restoreRemovedPlayers();
        });
    }

    loadKeepers() {
        // Add keepers to their respective positions
        this.keepers.forEach(keeper => {
            this.addPlayerToRoster(keeper, keeper.position, 1);
        });
    }

    addPlayerToRoster(player, position, slot) {
        const rosterKey = this.getRosterKey(position);
        if (rosterKey && this.roster[rosterKey].length < this.getMaxSlots(position)) {
            this.roster[rosterKey].push({
                ...player,
                rosterPosition: position,
                rosterSlot: slot
            });
            this.spentBudget += player.price;
            this.updateBudgetDisplay();
            this.updateRosterDisplay();
            return true;
        }
        return false;
    }

    getRosterKey(position) {
        const positionMap = {
            'QB': 'QB',
            'RB': 'RB', 
            'WR': 'WR',
            'TE': 'TE',
            'FLEX': 'FLEX',
            'BENCH': 'BENCH'
        };
        return positionMap[position];
    }

    getMaxSlots(position) {
        const maxSlots = {
            'QB': 2,
            'RB': 2,
            'WR': 2,
            'TE': 1,
            'FLEX': 2,
            'BENCH': 6
        };
        return maxSlots[position] || 0;
    }

    updateBudgetDisplay() {
        const remaining = this.startingBudget - this.spentBudget;
        document.getElementById('remaining-budget').textContent = remaining;
        document.getElementById('spent-budget').textContent = this.spentBudget;
        
        // Color coding for budget
        const remainingEl = document.getElementById('remaining-budget');
        if (remaining < 0) {
            remainingEl.style.color = '#e74c3c';
        } else if (remaining < 20) {
            remainingEl.style.color = '#f39c12';
        } else {
            remainingEl.style.color = '#27ae60';
        }
    }

    updateRosterDisplay() {
        // Update each position group
        Object.keys(this.roster).forEach(position => {
            const slots = document.querySelectorAll(`[data-position="${position}"]`);
            slots.forEach((slot, index) => {
                const player = this.roster[position][index];
                const content = slot.querySelector('.slot-content');
                
                if (player) {
                    content.className = 'slot-content filled';
                    content.innerHTML = `
                        <div class="player-name">${player.player_name || player.name}</div>
                        <div class="player-details">
                            ${player.team} • ${player.tier} • ADP: ${player.adp}
                        </div>
                        <div class="player-price">$${player.price}</div>
                        <button class="btn btn-remove" onclick="planner.removePlayerFromRoster('${position}', ${index})">
                            Remove
                        </button>
                    `;
                    slot.classList.add('filled');
                } else {
                    content.className = 'slot-content empty';
                    content.textContent = 'Empty';
                    slot.classList.remove('filled');
                }
            });
        });
    }

    renderPlayers() {
        // Apply current filter when rendering players
        this.filterPlayers();
    }

    sortPlayers(players) {
        // Define position priority order
        const positionOrder = { 'QB': 1, 'RB': 2, 'WR': 3, 'TE': 4 };
        
        return players.sort((a, b) => {
            // First sort by position priority
            const posDiff = positionOrder[a.position] - positionOrder[b.position];
            if (posDiff !== 0) return posDiff;
            
            // Then sort by price (high to low)
            return b.price - a.price;
        });
    }

    createPlayerCard(player) {
        const card = document.createElement('div');
        card.className = 'player-card';
        
        const positionClass = player.position.toLowerCase();
        const canAdd = this.canAddPlayer(player);
        
        card.innerHTML = `
            <div class="player-info">
                <div class="player-name">
                    <span class="position-badge ${positionClass}">${player.position}</span>
                    ${player.player_name}
                </div>
                <div class="player-stats">
                    ${player.team} • ${player.tier} • ADP: ${player.adp} • Risk: ${player.risk} • UP: ${player.up}
                </div>
            </div>
            <div class="player-actions">
                <div class="player-price">$${player.price}</div>
                <button class="btn btn-add" ${!canAdd ? 'disabled' : ''} onclick="planner.addPlayer('${player.player_name}')">
                    Add
                </button>
                <button class="btn btn-remove" onclick="planner.removePlayerFromList('${player.player_name}')">
                    Remove
                </button>
            </div>
        `;

        return card;
    }

    canAddPlayer(player) {
        const remainingBudget = this.startingBudget - this.spentBudget;
        if (remainingBudget < player.price) return false;

        // Check if we have space in the roster
        const rosterKey = this.getRosterKey(player.position);
        if (rosterKey && this.roster[rosterKey].length < this.getMaxSlots(player.position)) {
            return true;
        }

        // For QBs, only allow QB slots or bench (no FLEX)
        if (player.position === 'QB') {
            return this.roster.BENCH.length < 6;
        } else {
            // For non-QBs (RB, WR, TE), check if we can add to FLEX or BENCH
            return this.roster.FLEX.length < 2 || this.roster.BENCH.length < 6;
        }
    }

    addPlayer(playerName) {
        // Find player in current available list
        const player = this.players.find(p => p.player_name === playerName);
        if (!player) return;

        // Check if we have enough budget
        const remainingBudget = this.startingBudget - this.spentBudget;
        if (remainingBudget < player.price) {
            alert(`Insufficient budget! You need $${player.price} but only have $${remainingBudget} remaining.`);
            return;
        }

        // Try to add to position-specific slot first
        if (this.addPlayerToRoster(player, player.position, this.roster[player.position].length + 1)) {
            this.players = this.players.filter(p => p.player_name !== playerName);
            this.renderPlayers();
            return;
        }

        // For QBs, only allow QB slots or bench (no FLEX)
        if (player.position === 'QB') {
            if (this.addPlayerToRoster(player, 'BENCH', this.roster.BENCH.length + 1)) {
                this.players = this.players.filter(p => p.player_name !== playerName);
                this.renderPlayers();
                return;
            }
        } else {
            // For non-QBs, try to add to FLEX first, then BENCH
            if (this.roster.FLEX.length < 2) {
                if (this.addPlayerToRoster(player, 'FLEX', this.roster.FLEX.length + 1)) {
                    this.players = this.players.filter(p => p.player_name !== playerName);
                    this.renderPlayers();
                    return;
                }
            }
        }

        // Try to add to BENCH as last resort
        if (this.addPlayerToRoster(player, 'BENCH', this.roster.BENCH.length + 1)) {
            this.players = this.players.filter(p => p.player_name !== playerName);
            this.renderPlayers();
            return;
        }
    }

    removePlayerFromRoster(position, index) {
        const player = this.roster[position][index];
        if (!player) return;

        // Don't allow removal of keepers
        if (this.isKeeper(player)) {
            alert('Cannot remove keepers from roster!');
            return;
        }

        // Remove from roster
        this.roster[position].splice(index, 1);
        
        // Refund the budget
        this.spentBudget -= player.price;
        
        // Add player back to the available list
        this.players.push(player);
        
        // Update displays
        this.updateBudgetDisplay();
        this.updateRosterDisplay();
        this.renderPlayers(); // Re-render to update "Add" button states
    }

    isKeeper(player) {
        return this.keepers.some(keeper => 
            keeper.name === (player.player_name || player.name) && 
            keeper.position === player.position
        );
    }

    removePlayerFromList(playerName) {
        // Remove player from the available players list (client-side only)
        const player = this.players.find(p => p.player_name === playerName);
        if (player) {
                        this.removedPlayers.push(player);
            this.players = this.players.filter(p => p.player_name !== playerName);
            this.updateRemovedCount();
            this.renderPlayers();
        }
    }

    updateRemovedCount() {
        document.getElementById('removed-count').textContent = this.removedPlayers.length;
    }

    updateFilterUI() {
        // Update the UI elements to reflect current filter state
        document.getElementById('player-search').value = this.currentFilter.searchTerm;
        document.getElementById('position-filter').value = this.currentFilter.positionFilter;
        document.getElementById('max-price').value = this.currentFilter.maxPrice;
        this.updateBudgetRangeDisplay();
    }

    updateBudgetRangeDisplay() {
        const maxPrice = document.getElementById('max-price').value;
        document.getElementById('budget-range-display').textContent = maxPrice;
    }

    clearFilters() {
        this.currentFilter = {
            searchTerm: '',
            positionFilter: '',
            maxPrice: '70'
        };
        this.updateFilterUI();
        // Sort players after clearing filters
        this.players = this.sortPlayers(this.players);
        this.renderPlayers();
    }

    filterPlayers() {
        const filteredPlayers = this.players.filter(player => {
            const matchesSearch = player.player_name.toLowerCase().includes(this.currentFilter.searchTerm);
            const matchesPosition = !this.currentFilter.positionFilter || player.position === this.currentFilter.positionFilter;
            
            // Budget filter
            const maxPrice = parseInt(this.currentFilter.maxPrice);
            const matchesBudget = player.price <= maxPrice;
            
            return matchesSearch && matchesPosition && matchesBudget;
        });

        // Sort the filtered players before rendering
        const sortedPlayers = this.sortPlayers(filteredPlayers);
        this.renderFilteredPlayers(sortedPlayers);
    }

    renderFilteredPlayers(players) {
        const playersList = document.getElementById('players-list');
        playersList.innerHTML = '';

        players.forEach(player => {
            const playerCard = this.createPlayerCard(player);
            playersList.appendChild(playerCard);
        });
    }

    resetAll() {
        this.roster = {
            QB: [],
            RB: [],
            WR: [],
            TE: [],
            FLEX: [],
            BENCH: []
        };
        this.spentBudget = 0;
        this.removedPlayers = []; // Clear removed players
        this.players = [...this.originalPlayers]; // Restore all original players
        this.currentFilter = { searchTerm: '', positionFilter: '', maxPrice: '70' }; // Clear filters
        this.loadKeepers(); // Re-add keepers
        this.updateBudgetDisplay();
        this.updateRosterDisplay();
        this.updateRemovedCount();
        this.updateFilterUI();
        // Sort players after resetting
        this.players = this.sortPlayers(this.players);
        this.renderPlayers();
    }

    restoreRemovedPlayers() {
        // Restore all removed players back to the list
        this.players = [...this.originalPlayers];
        this.removedPlayers = [];
        this.currentFilter = { searchTerm: '', positionFilter: '', maxPrice: '70' }; // Clear filters
        this.updateRemovedCount();
        this.updateFilterUI();
        // Sort players after restoring them
        this.players = this.sortPlayers(this.players);
        this.renderPlayers();
    }
}

// Initialize the planner when the page loads
let planner;
document.addEventListener('DOMContentLoaded', () => {
    planner = new AuctionDraftPlanner();
});
