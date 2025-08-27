# Manual Testing Checklist for Auction Draft Planner

## 🧪 Test Setup
- [ ] Open http://localhost:8000 in your browser
- [ ] Verify the page loads without errors
- [ ] Check browser console for any JavaScript errors

## 📊 Initial State Tests
- [ ] **Starting Budget**: Should show $200
- [ ] **Keeper Integration**: 
  - [ ] Kyler Murray ($18) should be in QB 1 slot
  - [ ] Jameson Williams ($9) should be in WR 1 slot  
  - [ ] De'Von Achane ($13) should be in RB 1 slot
- [ ] **Budget Calculation**: Remaining budget should be $160 ($200 - $40)
- [ ] **Player List**: Should show all 171 players from CSV

## 🔄 Player Movement Tests

### Test 1: Add Player to Roster
- [ ] Find a player in the list (e.g., "Lamar Jackson")
- [ ] Click "Add" button
- [ ] **Expected**: Player should disappear from list and appear in roster
- [ ] **Expected**: Budget should decrease by player's price
- [ ] **Expected**: "Add" button should be disabled for that player

### Test 2: Remove Player from Roster
- [ ] Find the player you just added in the roster
- [ ] Click "Remove" button
- [ ] **Expected**: Player should disappear from roster and reappear in list
- [ ] **Expected**: Budget should increase (refund the price)
- [ ] **Expected**: "Add" button should be enabled again

### Test 3: Remove Player from List
- [ ] Find a player in the list
- [ ] Click "Remove" button (should be single click, no confirmation)
- [ ] **Expected**: Player should disappear from list permanently
- [ ] **Expected**: Removed count should increase

### Test 4: Restore Removed Players
- [ ] Click "Restore Removed Players" button
- [ ] **Expected**: All removed players should reappear in list
- [ ] **Expected**: Removed count should reset to 0

## 🛡️ Keeper Protection Tests
- [ ] Try to click "Remove" on Kyler Murray (QB slot)
- [ ] **Expected**: Should show alert "Cannot remove keepers from roster!"
- [ ] Try to click "Remove" on Jameson Williams (WR slot)
- [ ] **Expected**: Should show alert "Cannot remove keepers from roster!"
- [ ] Try to click "Remove" on De'Von Achane (RB slot)
- [ ] **Expected**: Should show alert "Cannot remove keepers from roster!"

## 📋 Roster Slot Tests
- [ ] **QB Slots**: Try adding 3 QBs (should only allow 2)
- [ ] **RB Slots**: Try adding 3 RBs (should only allow 2)
- [ ] **WR Slots**: Try adding 3 WRs (should only allow 2)
- [ ] **TE Slots**: Try adding 2 TEs (should only allow 1)
- [ ] **FLEX Slots**: Try adding 3 players to FLEX (should only allow 2)
- [ ] **BENCH Slots**: Try adding 7 players to bench (should only allow 6)

## 🏈 QB Flex Restriction Tests
- [ ] **QB to FLEX**: Try adding a 3rd QB when QB slots are full
- [ ] **Expected**: QB should go to BENCH, not FLEX
- [ ] **Verify**: Only RB/WR/TE can go to FLEX slots
- [ ] **Test**: Add 2 QBs, then try to add a 3rd QB
- [ ] **Expected**: 3rd QB should appear in bench, not flex

## 🔍 Search and Filter Tests
- [ ] **Search**: Type "Lamar" in search box
- [ ] **Expected**: Should only show players with "Lamar" in name
- [ ] **Position Filter**: Select "QB" from dropdown
- [ ] **Expected**: Should only show QBs
- [ ] **Clear Search**: Clear search box
- [ ] **Expected**: Should show all players again

## 📊 Player Sorting Tests
- [ ] **Initial Load**: Check that players are sorted by position (QB, RB, WR, TE) then by price (high to low)
- [ ] **After Adding Player**: Add a player and verify remaining players maintain sort order
- [ ] **After Removing Player**: Remove a player and verify they go back to correct sorted position
- [ ] **After Reset**: Click "Reset All" and verify players return to sorted order
- [ ] **After Restore**: Click "Restore Removed Players" and verify players return to sorted order
- [ ] **Filter Persistence**: Apply filters and verify sorted order is maintained within filtered results

## 🔄 Filter Persistence Tests
- [ ] **Filter + Add**: Select "RB" filter, then add a player
- [ ] **Expected**: Filter should persist, still showing only RBs
- [ ] **Filter + Remove**: Select "WR" filter, then remove a player from roster
- [ ] **Expected**: Filter should persist, still showing only WRs
- [ ] **Mixed Filter**: Type "Jackson" and select "QB" filter
- [ ] **Expected**: Should show only QBs named Jackson
- [ ] **Add with Filter**: Add a player while filtered
- [ ] **Expected**: Filter should remain active

## 💰 Budget Filter Tests
- [ ] **Single Slider Interface**: Verify max price slider is visible and functional
- [ ] **Max Price Slider**: Drag slider from right to left to decrease max price
- [ ] **Expected**: Should only show players at or below the selected price
- [ ] **Price Display**: Check that the label shows current max price (e.g., "Max Price: $30")
- [ ] **Filter Persistence**: Add a player while budget filter is active
- [ ] **Expected**: Budget filter should persist, slider maintains position

## 🧹 Clear Filters Tests
- [ ] **Clear All Filters**: Set search, position, and budget filters, then click "Clear Filters"
- [ ] **Expected**: All filters should be reset, showing all players
- [ ] **Clear After Add**: Add a player with filters active, then clear filters
- [ ] **Expected**: All filters should clear, player should remain in roster

## 💰 Budget Management Tests
- [ ] **Starting Budget**: Verify starting budget is $183
- [ ] **Budget Display**: Check that remaining and spent budget add up to $183
- [ ] **Change Starting Budget**: Change to $150
- [ ] **Expected**: Remaining budget should update accordingly
- [ ] **Overspend**: Try to add players until budget goes negative
- [ ] **Expected**: "Add" buttons should be disabled when insufficient budget
- [ ] **Budget Error Message**: Try to add a player that costs more than remaining budget
- [ ] **Expected**: Should show alert "Insufficient budget! You need $X but only have $Y remaining."
- [ ] **Budget Colors**: 
  - [ ] Green when plenty of budget remaining
  - [ ] Yellow when budget is low (< $20)
  - [ ] Red when budget is negative

## 🔄 Reset Functionality
- [ ] Add several players to roster
- [ ] Remove some players from list
- [ ] Click "Reset All" button
- [ ] **Expected**: 
  - [ ] All roster slots should be empty (except keepers)
  - [ ] All players should be back in list
  - [ ] Budget should reset to starting amount
  - [ ] Keepers should be re-added to roster

## 🎯 Edge Cases
- [ ] **Add to Full Position**: Fill all QB slots, then try to add another QB
- [ ] **Expected**: Should add to FLEX or BENCH instead
- [ ] **Add to Full Roster**: Fill all slots, then try to add player
- [ ] **Expected**: "Add" button should be disabled
- [ ] **Remove Last Player**: Remove all non-keeper players
- [ ] **Expected**: List should be empty except for removed players

## ✅ Success Criteria
- [ ] All player movements work correctly
- [ ] Budget calculations are accurate
- [ ] Keepers cannot be removed
- [ ] Slot limits are enforced
- [ ] Search and filter work properly
- [ ] Reset functionality works completely
- [ ] No JavaScript errors in console
- [ ] UI is responsive and user-friendly

## 🐛 Bug Reporting
If any test fails, note:
- What you were trying to do
- What actually happened
- What you expected to happen
- Browser and console errors (if any)
