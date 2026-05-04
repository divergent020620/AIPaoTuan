const State = {
  worlds: [], characters: [], sessions: [],
  currentWorld: null, currentCharacter: null, currentSession: null,
  activePanel: 'world-lobby',
  genreTemplates: null,

  async refresh() {
    try { this.worlds = await API.worlds.list(); } catch(e) { console.error(e); }
    try { this.characters = await API.characters.list(); } catch(e) { console.error(e); }
    try { this.sessions = await API.sessions.list(); } catch(e) { console.error(e); }
    if (!this.genreTemplates) {
      try { this.genreTemplates = await API.worlds.templates(); } catch(e) {}
    }
  },

  async loadWorld(id) { this.currentWorld = await API.worlds.get(id); },
  async loadCharacter(id) { this.currentCharacter = await API.characters.get(id); },
  async loadSession(id) { this.currentSession = await API.sessions.get(id); },

  navigate(panel) {
    document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
    document.getElementById(panel)?.classList.add('active');
    document.querySelectorAll('nav a').forEach(a => a.classList.remove('active'));
    document.querySelector(`nav a[data-panel="${panel}"]`)?.classList.add('active');
    this.activePanel = panel;
    App.renderPanel(panel);
  },

  toast(msg, type='success') {
    const t = document.createElement('div'); t.className = `toast toast-${type}`; t.textContent = msg;
    document.body.appendChild(t); setTimeout(() => t.remove(), 3500);
  }
};
