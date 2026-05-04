const CharPanel = {
  renderLobby() {
    const p = document.getElementById('character-lobby');
    p.innerHTML = `<div class="page-title">👤 角色大厅</div>
      <div class="header-actions"><button class="btn btn-primary btn-lg" onclick="State.navigate('character-generator')">+ 创建新角色</button></div>
      <div class="card-grid" id="char-grid"></div>`;
    this._renderCards();
  },
  _renderCards() {
    const cg = document.getElementById('char-grid'); if(!cg) return;
    if (!State.characters.length) { cg.innerHTML='<div class="card card-glass" style="text-align:center;padding:40px"><p style="color:var(--text-dim)">还没有角色，点击上方按钮创建一个吧 🎭</p></div>'; return; }
    cg.innerHTML='';
    State.characters.forEach(c => {
      const id = c.identity||{}, b = c.body||{}, sh = c.sexual_history||{}, dl = c.derived_stats||{}, pl = c.progression||{};
      const gLabel = TR.gender[id.gender]||id.gender||'';
      const gIcon = TR.genderIcons[gLabel]||'👤';
      const raceLabel = TR.race[id.race]||id.race||'';
      const hp = dl.current_hp||0; const maxHp = dl.max_hp||0;
      const d=document.createElement('div'); d.className='card card-glass';
      d.innerHTML=`<div style="font-size:1.05rem;font-weight:600;color:var(--amber-300)">${gIcon} ${c.name}</div>
        <div style="font-size:0.75rem;color:var(--text-dim)">${raceLabel} · Lv.${pl.level||1} · ${gLabel} · ${id.age||'?'}岁</div>
        <div style="font-size:0.72rem;color:var(--text-dim);margin:2px 0">${b.height_cm||'?'}cm · ❤️${hp}/${maxHp}</div>
        <div style="font-size:0.72rem;color:var(--text-dim);margin-bottom:6px">💋${sh.total_encounters||0}次/${sh.total_partners||0}人 · ${c.sexuality?.orientation||''}</div>
        <div style="display:flex;gap:5px;flex-wrap:wrap">
          <button class="btn btn-primary btn-sm" onclick="GamePanel.createAndEnter('${c.world_id}','${c.id}')">▶ 开始</button>
          <button class="btn btn-secondary btn-sm" onclick="State.loadCharacter('${c.id}').then(()=>State.navigate('character-editor'))">✏️ 编辑</button>
          <button class="btn btn-danger btn-sm" onclick="if(confirm('删除角色？')){API.characters.delete('${c.id}');State.refresh().then(()=>CharPanel.renderLobby())}">🗑️</button></div>`;
      cg.appendChild(d);
    });
  },
  renderGenerator() {
    document.getElementById('character-generator').innerHTML=`<div class="page-title">🎲 生成新角色</div><div class="card card-glass">
      <div class="editor-grid"><div class="form-group"><label>所属世界</label><select id="cg-world">${State.worlds.map(w=>`<option value="${w.id}">${w.name}</option>`).join('')}</select></div>
      <div class="form-group"><label>种族</label><select id="cg-race">${Object.entries(TR.race).map(([k,v])=>`<option value="${k}">${v}</option>`).join('')}</select></div>
      <div class="form-group"><label>性别</label><select id="cg-gender">${Object.entries(TR.gender).map(([k,v])=>`<option value="${k}">${v}</option>`).join('')}</select></div></div>
      <div class="editor-grid"><div class="form-group"><label>生成风格</label><select id="cg-style">${Object.entries(TR.style).map(([k,v])=>`<option value="${k}">${v}</option>`).join('')}</select></div>
      <div class="form-group"><label>种子词</label><div style="display:flex;gap:6px"><input id="cg-seed" placeholder="留空则随机生成"><button class="btn btn-secondary btn-sm" onclick="document.getElementById('cg-seed').value=Math.random().toString(36).substring(2,10).toUpperCase()">🎲</button></div></div></div>
      <button class="btn btn-primary btn-lg" onclick="CharPanel.generate()" style="margin-top:12px">✨ 生成角色</button><div id="cg-preview" style="margin-top:12px"></div></div>`;
  },
  async generate() {
    document.getElementById('cg-preview').innerHTML='<div class="card" style="text-align:center"><div class="loading"></div> 生成角色中...</div>';
    try {
      const params={world_id:document.getElementById('cg-world').value,race:document.getElementById('cg-race').value,gender:document.getElementById('cg-gender').value,generation_style:document.getElementById('cg-style').value,seed_word:document.getElementById('cg-seed').value.trim()};
      const c=await API.characters.generate(params);
      const id=c.identity||{},body=c.body||{},sex=c.sexuality||{},hist=c.sexual_history||{},attr=c.attributes||{};
      document.getElementById('cg-preview').innerHTML=`<div class="card" style="border-color:var(--amber-500)">
        <div style="font-size:1.2rem;font-weight:700;color:var(--amber-300)">🧝 ${c.name}</div>
        <div style="font-size:0.82rem">${TR.race[id.race]||id.race||''} | ${TR.gender[id.gender]||id.gender||''} | ${id.age||'?'}岁</div>
        <div style="font-size:0.78rem">身:${body.height_cm||'?'}cm | B${body.measurements?.bust_cm||'?'} W${body.measurements?.waist_cm||'?'} H${body.measurements?.hip_cm||'?'} | ${body.measurements?.cup_size||''}杯</div>
        <div style="font-size:0.75rem">💪${attr.strength||0} 🏃${attr.dexterity||0} 🛡️${attr.constitution||0} 🧠${attr.intelligence||0} 👁️${attr.wisdom||0} 🎭${attr.charisma||0}</div>
        <div style="font-size:0.75rem">性向:${sex.orientation||''} | 性欲${'●'.repeat(sex.libido||0)}${'○'.repeat(10-(sex.libido||0))} | ${sex.dominance||''}</div>
        <div style="font-size:0.75rem">性癖: ${(sex.kinks||[]).map(k=>k.name||k).slice(0,6).join('、')||'无'}</div>
        <div style="font-size:0.75rem">💋总次数:${hist.total_encounters||0} | 伴侣:${hist.total_partners||0}人</div>
        <div style="margin-top:8px;display:flex;gap:6px">
          <button class="btn btn-primary btn-sm" onclick="CharPanel.saveGenerated()">💾 保存角色</button>
          <button class="btn btn-secondary btn-sm" onclick="CharPanel.generate()">🔄 重新生成</button></div></div>`;
      window._lastGeneratedChar=c;
    }catch(e){document.getElementById('cg-preview').innerHTML=`<div class="card">❌ 生成失败: ${e}</div>`;}
  },
  async saveGenerated() {
    if(!window._lastGeneratedChar)return;
    await State.refresh();State.navigate('character-lobby');State.toast('角色已保存');
  },
};
