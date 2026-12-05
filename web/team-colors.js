const teamLabel = document.getElementById('team-name');
const applyTeamColor = () => {
  teamLabel.className = '';
  const team = teamLabel.textContent.trim().toLowerCase();
  if (['red', 'blue', 'green', 'yellow'].includes(team)) {
    teamLabel.classList.add(`team-name-${team}`);
  }
};
new MutationObserver(applyTeamColor).observe(teamLabel, { childList: true, characterData: true, subtree: true });
applyTeamColor();
