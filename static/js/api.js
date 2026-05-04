const API = {
  base: '',
  async get(path) { const r = await fetch(this.base + path); if (!r.ok) throw await r.text(); return r.json(); },
  async post(path, body) { const r = await fetch(this.base + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }); if (!r.ok) throw await r.text(); return r.json(); },
  async put(path, body) { const r = await fetch(this.base + path, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }); if (!r.ok) throw await r.text(); return r.json(); },
  async del(path) { await fetch(this.base + path, { method: 'DELETE' }); },

  worlds: {
    templates: () => API.get('/api/world/templates'),
    list: () => API.get('/api/world/list'),
    get: (id) => API.get(`/api/world/${id}`),
    generate: (p) => API.post('/api/world/generate', p),
    generatePreview: (s, g) => API.get(`/api/world/generate-preview?seed_word=${s}&genre=${g}`),
    update: (id, d) => API.put(`/api/world/${id}`, d),
    delete: (id) => API.del(`/api/world/${id}`),
    aiEnhance: (id) => API.post(`/api/world/${id}/ai-enhance`, {}),
  },
  characters: {
    list: () => API.get('/api/characters/list'),
    get: (id) => API.get(`/api/characters/${id}`),
    generate: (p) => API.post('/api/characters/generate', p),
    update: (id, d) => API.put(`/api/characters/${id}`, d),
    delete: (id) => API.del(`/api/characters/${id}`),
    relationships: (id) => API.get(`/api/characters/${id}/relationships`),
    updateRelationship: (id, nid, d) => API.put(`/api/characters/${id}/relationships/${nid}`, d),
    recordEncounter: (id, d) => API.post(`/api/characters/${id}/sex/encounter`, d),
    sexStats: (id) => API.get(`/api/characters/${id}/sex/stats`),
  },
  sessions: {
    list: () => API.get('/api/sessions/list'),
    get: (id) => API.get(`/api/sessions/${id}`),
    create: (d) => API.post('/api/sessions', d),
    update: (id, d) => API.put(`/api/sessions/${id}`, d),
    action: (id, action, dice) => API.post(`/api/sessions/${id}/action`, { action, use_dice: dice || null }),
    actionWithResult: (id, action, diceResult) => API.post(`/api/sessions/${id}/action`, { action, dice_result: diceResult }),
    delete: (id) => API.del(`/api/sessions/${id}`),
    summary: (id) => API.get(`/api/sessions/${id}/summary`),
  },
  dice: {
    roll: (e) => API.post('/api/dice/roll', { expression: e }),
  },
  admin: {
    health: () => API.get('/api/health'),
    config: () => API.get('/api/config'),
    updateConfig: (d) => API.put('/api/config', d),
    seeds: () => API.get('/api/seeds'),
    seedTable: (t) => API.get(`/api/seeds/${t}`),
  }
};
