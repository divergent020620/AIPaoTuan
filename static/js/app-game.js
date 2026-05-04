const GamePanel = {
  async render() {
    const p = document.getElementById('game-terminal');
    const s = State.currentSession;
    if (!s) {
      const sessions = State.sessions || [];
      if (sessions.length > 0) {
        p.innerHTML = `<div class="page-title">🎮 继续冒险</div><div class="card-grid" id="sess-list"></div>`;
        const sl = document.getElementById('sess-list');
        sessions.filter(x=>x.status==='active').forEach(s=>{
          const d=document.createElement('div');d.className='card card-glass';d.style.borderLeft='3px solid var(--amber-500)';
          d.innerHTML=`<div style="font-weight:600;color:var(--amber-300)">📖 ${s.location||'冒险中'} · ${s.chapter||''}</div><div style="font-size:0.72rem;color:var(--text-dim)">${s.updated_at?.slice(0,16)||''}</div><button class="btn btn-primary btn-sm" style="margin-top:6px" onclick="GamePanel.resume('${s.id}')">▶ 继续</button>`;
          sl.appendChild(d);
        });
      } else {
        p.innerHTML = `<div class="card card-glass" style="text-align:center;padding:40px;max-width:500px;margin:60px auto">
          <div style="font-size:2rem;margin-bottom:10px">🎭</div><p style="color:var(--text-dim);margin-bottom:12px">还没有冒险存档</p>
          <p style="font-size:0.78rem;color:var(--text-dim)">回到「🌍 世界」选择一个世界开始冒险</p>
          <button class="btn btn-primary" style="margin-top:12px" onclick="State.navigate('world-lobby')">前往世界大厅</button></div>`;
      }
      return;
    }
    await this._ensureLoaded();
    const c = State.currentCharacter, sess = State.currentSession;
    this._renderUI(c, sess);
  },

  async _ensureLoaded() {
    const s = State.currentSession; if (!s) return;
    if (!State.currentCharacter || State.currentCharacter.id !== s.character_id) State.currentCharacter = await API.characters.get(s.character_id);
    if (!State.currentWorld || State.currentWorld.id !== s.world_id) State.currentWorld = await API.worlds.get(s.world_id);
  },

  _renderUI(c, s) {
    const p = document.getElementById('game-terminal');
    const id=c?.identity||{}, body=c?.body||{}, attr=c?.attributes||{}, dl=c?.derived_stats||{}, inv=c?.inventory||{}, eq=inv.equipped||{}, sk=c?.skills||[], css=c?.current_sexual_status||{}, wallet=c?.wallet||{}, pl=c?.progression||{};
    const gs=s.game_state||{};
    const raceLabel=TR.race[id.race]||id.race||'';
    const mh=eq.main_hand?.name||'空手'; const armor=eq.armor?.name||'无甲';
    const arousal=css?.current_arousal||0;
    const hpratio=dl.current_hp>0?Math.round((dl.current_hp/(dl.max_hp||1))*100):0;
    const attrMod = (v) => { const m = Math.floor((v-10)/2); return m>=0?`+${m}`:`${m}`; };
    const attrOrder = ['strength','dexterity','constitution','intelligence','wisdom','charisma','luck'];
    const attrIcons = {strength:'💪',dexterity:'🏃',constitution:'🛡️',intelligence:'🧠',wisdom:'👁️',charisma:'🎭',luck:'🍀'};
    const attrLabels = {strength:'力量',dexterity:'敏捷',constitution:'体质',intelligence:'智力',wisdom:'感知',charisma:'魅力',luck:'运气'};
    let attrRows=''; attrOrder.forEach(k=>{ const v=attr[k]||10; const m=attrMod(v); attrRows+=`<div style="display:flex;justify-content:space-between;font-size:0.7rem;padding:2px 0"><span>${attrIcons[k]} ${attrLabels[k]}</span><span style="font-weight:600;color:${m>=0?'var(--success)':'var(--danger)'}">${v} (${m})</span></div>`; });
    const xpPct = pl.xp_to_next ? Math.round((pl.experience||0)/(pl.xp_to_next||1)*100) : 0;
    const backpackItems = (inv.backpack||[]).slice(0,6).map(x=>`${x.name}×${x.qty}`).join(', ')||'空';
    const skinTone = body.skin_tone||''; const hair=body.hair_color||''; const eyes=body.eye_color||'';
    const allSkills = (sk||[]).slice(0,10).map(x=>`<div style="display:flex;justify-content:space-between;font-size:0.65rem;padding:1px 0"><span>${TR.skillCat[x.category]||x.category}:${x.name}</span><span>${'●'.repeat(x.level)}${'○'.repeat(10-x.level)}</span></div>`).join('');

    p.innerHTML=`<div style="display:flex;gap:12px;height:calc(100vh - 120px)">
      <div class="card card-glass" style="width:260px;flex-shrink:0;overflow-y:auto;font-size:0.7rem" id="gm-sidebar">
        <div style="font-weight:700;color:var(--amber-400);font-size:0.95rem;margin-bottom:2px">🧝 ${c?.name||'角色'}</div>
        <div style="color:var(--text-dim);font-size:0.68rem;margin-bottom:6px">${raceLabel} · Lv.${pl.level||1} · ${id.age||'?'}岁</div>
        <div style="display:flex;gap:4px;margin-bottom:6px"><button class="btn btn-secondary btn-sm" style="flex:1;font-size:0.65rem;padding:3px 6px" onclick="GamePanel._switchSidebarTab('status')" id="sbt-status">📊 状态</button><button class="btn btn-secondary btn-sm" style="flex:1;font-size:0.65rem;padding:3px 6px" onclick="GamePanel._switchSidebarTab('skills')" id="sbt-skills">🎯 技能</button></div>
        <div id="sb-content"></div>
        <hr style="border-color:var(--shadow-600);margin:6px 0">
        <div style="font-weight:600;font-size:0.7rem;margin-bottom:4px">🎲 快捷骰子</div>
        <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:2px">
          <button class="btn btn-secondary btn-sm" onclick="GamePanel.rollQuick('1d20')" title="d20检定·技能/攻击/豁免">d20</button>
          <button class="btn btn-secondary btn-sm" onclick="GamePanel.rollQuick('1d8')" title="d8伤害·长剑/战斧">d8</button>
          <button class="btn btn-secondary btn-sm" onclick="GamePanel.rollQuick('1d6')" title="d6伤害·短剑/匕首">d6</button>
          <button class="btn btn-secondary btn-sm" onclick="GamePanel.rollQuick('3d6')" title="3d6·属性/伤害">3d6</button>
          <button class="btn btn-secondary btn-sm" onclick="GamePanel.rollQuick('1d100')" title="d100·随机判定">d100</button>
          <button class="btn btn-secondary btn-sm" onclick="GamePanel.showDicePanel()" title="自定义骰子表达式">🎲</button>
        </div>
        <div class="dice-tooltip">点击按钮：结果插入输入框</div>
        <hr style="border-color:var(--shadow-600);margin:6px 0">
        <button class="btn btn-danger btn-sm" style="width:100%;font-size:0.68rem" onclick="GamePanel.leave()">⚠️ 退出冒险（自动存档）</button></div>
      <div style="flex:1;display:flex;flex-direction:column">
        <div class="card card-glass" style="flex:1;overflow-y:auto;margin-bottom:8px;font-size:0.86rem;line-height:1.6" id="gm-log"></div>
        <div id="gm-stat-notify" style="min-height:20px;padding:2px 0;font-size:0.72rem;color:var(--amber-400)"></div>
        <div style="font-size:0.68rem;color:var(--text-dim);margin-bottom:4px">💡 行动后AI会要求检定→系统自动掷骰显示结果 · 可以用 <code>{{3d6}}</code> 自行掷骰</div>
        <div style="display:flex;gap:8px">
          <textarea id="gm-input" placeholder="描述你的行动..." style="flex:1;min-height:38px" onkeydown="if(event.key==='Enter'&&!event.shiftKey){event.preventDefault();GamePanel.sendAction()}"></textarea>
          <button class="btn btn-primary" onclick="GamePanel.sendAction()">发送</button>
        </div>
      </div></div>`;
    window._sbStatus=this._sbStatusHTML(c,s,hpratio,mh,armor,dl,wallet,attrRows,skinTone,hair,eyes,body,id,arousal,css,gs,attrMod,attrOrder,attrIcons,attrLabels);
    window._sbSkills=this._sbSkillsHTML(c,sk,allSkills,pl,xpPct,inv,backpackItems);
    document.getElementById('sb-content').innerHTML=window._sbStatus;
    document.getElementById('sbt-status').className='btn btn-sm';
    document.getElementById('sbt-status').style.cssText='flex:1;font-size:0.65rem;padding:3px 6px;background:var(--amber-500);color:var(--shadow-900)';
    this._renderLog(s);
    if (!s.game_state) s.game_state = {};
    if (!s.game_state.intro_shown) {
      s.game_state.intro_shown = true;
      setTimeout(() => this._autoGreet(), 500);
    }
  },

  _sbStatusHTML(c,s,hpratio,mh,armor,dl,wallet,attrRows,skinTone,hair,eyes,body,id,arousal,css,gs,attrMod,attrOrder,attrIcons,attrLabels){
    return `<div class="sidebar-stat">📍 ${gs.current_location||'未知'}</div><div class="sidebar-stat">⏰ ${gs.current_time||'冒险之始'}</div>
      <div class="sidebar-stat">🌤️ ${gs.weather||'—'} · 🌙 ${gs.moon_phase||'—'}</div>
      <hr style="border-color:var(--shadow-600);margin:4px 0">
      <div class="sidebar-stat">❤️ 生命 <b style="color:${hpratio>50?'var(--success)':hpratio>25?'var(--warning)':'var(--danger)'}">${dl.current_hp||0}/${dl.max_hp||0} [${hpratio}%]</b></div>
      <div class="sidebar-stat">🛡️ AC${dl.armor_class||10} · ⚔️ ${mh} · 🛡️ ${armor}</div>
      <div class="sidebar-stat">💰 ${wallet.gold_dragon||0}金龙 ${wallet.silver_scale||0}银鳞</div>
      <div class="sidebar-stat">⭐ Lv.${c?.progression?.level||1} · EXP ${c?.progression?.experience||0}/${c?.progression?.xp_to_next||1000}</div>
      <hr style="border-color:var(--shadow-600);margin:4px 0"><div style="font-weight:600;font-size:0.68rem;margin-bottom:2px">📊 属性</div>${attrRows}
      <hr style="border-color:var(--shadow-600);margin:4px 0">
      <div class="sidebar-stat">🧠 理智 ${dl.sanity?.current||100}/${dl.sanity?.max||100}</div>
      <div class="sidebar-stat" style="color:var(--rose-400)">💋 欲望 ${arousal}% ${'█'.repeat(Math.round(arousal/10))}${'░'.repeat(10-Math.round(arousal/10))}</div>
      ${arousal>=60?`<div style="font-size:0.63rem;color:var(--rose-400)">⚠️ 身体已有明显需求</div>`:''}
      <hr style="border-color:var(--shadow-600);margin:4px 0"><div style="font-weight:600;font-size:0.68rem;margin-bottom:2px">👤 外貌</div>
      <div class="sidebar-stat">${hair}·${eyes}·${skinTone}</div>
      <div class="sidebar-stat">${body.height_cm||'?'}cm ${body.weight_kg||'?'}kg</div>
      <div class="sidebar-stat">B${body.measurements?.bust_cm||'?'} W${body.measurements?.waist_cm||'?'} H${body.measurements?.hip_cm||'?'} ${body.measurements?.cup_size||''}</div>
      <hr style="border-color:var(--shadow-600);margin:4px 0"><div style="font-weight:600;font-size:0.68rem;margin-bottom:2px">📜 任务</div>
      ${(gs.active_quests||[]).length?gs.active_quests.map(q=>`<div class="sidebar-stat">📌 ${q.title||''}</div>`).join(''):'<div class="sidebar-stat" style="color:var(--text-dim)">暂无</div>'}`;
  },

  _sbSkillsHTML(c,sk,allSkills,pl,xpPct,inv,backpackItems){
    return `<div style="font-size:0.68rem;margin-bottom:4px">⭐ Lv.${pl.level||1} · EXP ${pl.experience||0}/${pl.xp_to_next||1000} <span style="color:var(--amber-400)">[${xpPct}%]</span></div>
      <div style="background:var(--shadow-800);border-radius:4px;height:4px;margin-bottom:6px"><div style="background:var(--amber-500);height:100%;width:${xpPct}%;border-radius:4px"></div></div>
      <hr style="border-color:var(--shadow-600);margin:4px 0"><div style="font-weight:600;font-size:0.68rem;margin-bottom:2px">🎯 技能等级</div>${allSkills||'<div style="color:var(--text-dim);font-size:0.65rem">暂无</div>'}
      <hr style="border-color:var(--shadow-600);margin:4px 0"><div style="font-weight:600;font-size:0.68rem;margin-bottom:2px">🎒 背包</div><div style="font-size:0.63rem;color:var(--text-dim)">${backpackItems}</div>
      <hr style="border-color:var(--shadow-600);margin:4px 0"><div style="font-weight:600;font-size:0.68rem;margin-bottom:2px">💑 性向</div><div class="sidebar-stat" style="font-size:0.63rem">${c?.sexuality?.orientation||''} · 欲${c?.sexuality?.libido||'?'}/10</div>`;
  },

  _switchSidebarTab(tab) {
    const content=document.getElementById('sb-content');
    const btS=document.getElementById('sbt-status');
    const btK=document.getElementById('sbt-skills');
    if(tab==='status'){content.innerHTML=window._sbStatus;btS.style.cssText='flex:1;font-size:0.65rem;padding:3px 6px;background:var(--amber-500);color:var(--shadow-900);border-radius:var(--radius)';btK.style.cssText='flex:1;font-size:0.65rem;padding:3px 6px;background:var(--shadow-600);color:var(--text)';}
    else{content.innerHTML=window._sbSkills;btK.style.cssText='flex:1;font-size:0.65rem;padding:3px 6px;background:var(--amber-500);color:var(--shadow-900);border-radius:var(--radius)';btS.style.cssText='flex:1;font-size:0.65rem;padding:3px 6px;background:var(--shadow-600);color:var(--text)';}
  },

  _refreshSidebarStats() {
    const c = State.currentCharacter; const s = State.currentSession; if(!c||!s) return;
    const id=c?.identity||{}, body=c?.body||{}, attr=c?.attributes||{}, dl=c?.derived_stats||{}, inv=c?.inventory||{}, eq=inv.equipped||{}, sk=c?.skills||[], pl=c?.progression||{};
    window._sbStatus = this._sbStatusHTML(c,s,dl.current_hp>0?Math.round((dl.current_hp/(dl.max_hp||1))*100):0,eq.main_hand?.name||'空手',eq.armor?.name||'无甲',dl,wallet=c?.wallet||{},
      (()=>{let r='';['strength','dexterity','constitution','intelligence','wisdom','charisma','luck'].forEach(k=>{const v=attr[k]||10;const m=Math.floor((v-10)/2);r+=`<div style="display:flex;justify-content:space-between;font-size:0.7rem;padding:2px 0"><span>${({strength:'💪力量',dexterity:'🏃敏捷',constitution:'🛡️体质',intelligence:'🧠智力',wisdom:'👁️感知',charisma:'🎭魅力',luck:'🍀运气'}[k])}</span><span style="font-weight:600;color:${m>=0?'var(--success)':'var(--danger)'}">${v} (${m>=0?'+'+m:m})</span></div>`;});return r;})(),
      body.skin_tone||'',body.hair_color||'',body.eye_color||'',body,id,c?.current_sexual_status?.current_arousal||0,c?.current_sexual_status||{},s.game_state||{});
    const xpPct = pl.xp_to_next ? Math.round((pl.experience||0)/(pl.xp_to_next||1)*100) : 0;
    const backpackItems = (inv.backpack||[]).slice(0,6).map(x=>`${x.name}×${x.qty}`).join(', ')||'空';
    const allSkills = (sk||[]).slice(0,10).map(x=>`<div style="display:flex;justify-content:space-between;font-size:0.65rem;padding:1px 0"><span>${TR.skillCat[x.category]||x.category}:${x.name}</span><span>${'●'.repeat(x.level)}${'○'.repeat(10-x.level)}</span></div>`).join('');
    window._sbSkills = this._sbSkillsHTML(c,sk,allSkills,pl,xpPct,inv,backpackItems);
    const sb = document.getElementById('sb-content'); if(sb){ const activeTab = document.getElementById('sbt-status').style.background.includes('amber') ? 'status' : 'skills'; sb.innerHTML = activeTab==='status' ? window._sbStatus : window._sbSkills; }
  },

  _renderLog(s) {
    const log = document.getElementById('gm-log'); if(!log) return;
    const history = s.conversation_history || [];
    if (history.length <= 1) {
      log.innerHTML = `<div style="text-align:center;color:var(--text-dim);padding:40px"><div style="font-size:2rem;margin-bottom:10px">🎭</div><p>冒险即将开始...</p><p style="font-size:0.78rem">输入你的第一个行动，让DM为你展开这个世界的画卷</p></div>`; return;
    }
    log.innerHTML='';
    history.slice(1).forEach(msg=>{
      const d=document.createElement('div');
      if(msg.role==='system'||msg.role==='dice'){
        const color = msg.color || 'var(--amber-400)';
        d.innerHTML=`<div style="text-align:center;margin:4px 0;padding:6px 10px;background:rgba(0,0,0,0.25);border-radius:8px;font-size:0.75rem;line-height:1.4"><span style="color:${color}">${msg.content.replace(/\n/g,'<br>')}</span></div>`;
      }else if(msg.role==='user'){
        d.innerHTML=`<div class="gm-msg-user"><div class="gm-bubble-user">${msg.content.replace(/\n/g,'<br>')}</div></div>`;
      }else{
        d.innerHTML=`<div class="gm-msg-dm"><div class="gm-bubble-dm">${msg.content.replace(/\n/g,'<br>')}</div></div>`;
      }
      log.appendChild(d);
    });
    log.scrollTop=log.scrollHeight;
  },

  async _autoGreet() {
    const log = document.getElementById('gm-log'); if(!log) return;
    const loadD = document.createElement('div');
    loadD.innerHTML='<div style="text-align:left;margin:6px 0;color:var(--text-dim);font-size:0.78rem"><div class="loading"></div> DM正在为你展开这个世界...</div>';
    log.appendChild(loadD);
    try {
      const res = await API.sessions.action(State.currentSession.id, '系统指令：现在是游戏开始。请做以下事情：1)用两段文字介绍这个世界和当前场景的细节 2)介绍我扮演的角色的外貌、职业背景 3)描述周围可互动的NPC或物品 4)最后以抉择结束。不要省略任何步骤，开场就要给我沉浸感。');
      loadD.remove();
      const dmD = document.createElement('div');
      dmD.innerHTML=`<div class="gm-msg-dm"><div class="gm-bubble-dm">${(res.dm_response||'[DM暂时无回应]').replace(/\n/g,'<br>')}</div></div>`;
      log.appendChild(dmD);
      if (res.choices && res.choices.length > 0) this._renderChoices(res.choices, log);
      log.scrollTop=log.scrollHeight;
      State.currentSession = await API.sessions.get(State.currentSession.id);
    } catch(e) {
      loadD.remove();
      log.innerHTML += `<div style="font-size:0.78rem;color:var(--danger);padding:4px">❌ ${e}<br><small>请检查API Key是否正确配置</small></div>`;
    }
  },

  async sendChoiceAction(choice) {
    const log=document.getElementById('gm-log'); if(!log) return;
    const actionText = choice.title || '';
    const diff = choice.difficulty || 0;
    const attr = choice.attribute || '';
    const needRoll = attr && attr !== '无' && diff > 0;

    // Show user message
    const userD=document.createElement('div');
    userD.innerHTML=`<div class="gm-msg-user"><div class="gm-bubble-user">${actionText.replace(/\n/g,'<br>')}</div></div>`;
    log.appendChild(userD);

    let dr = null;
    if (needRoll) {
      // Auto-roll d20 and show result immediately
      try {
        dr = await API.dice.roll('1d20');
        const total = dr.total + 0;
        const success = total >= diff;
        const crit = dr.rolls && dr.rolls[0] === 20;
        const critFail = dr.rolls && dr.rolls[0] === 1;
        let verdict, color;
        if (crit) { verdict = `🎉 自然20！大成功！`; color = '#f0c060'; }
        else if (critFail) { verdict = `💀 自然1！大失败！`; color = '#d94a4a'; }
        else if (success) { verdict = `✅ 成功 (≥ DC${diff})`; color = '#3cab6b'; }
        else { verdict = `❌ 失败 (< DC${diff})`; color = '#d94a4a'; }

        const diceDiv = document.createElement('div');
        diceDiv.innerHTML = `<div style="text-align:center;margin:4px 0;padding:6px 10px;background:rgba(0,0,0,0.25);border-radius:8px;font-size:0.75rem;line-height:1.4">
          <span style="color:${color}">🎲 ${attr}检定 · d20<br>掷骰: ${dr.detail} = ${dr.total} · DC${diff}<br>${verdict}</span></div>`;
        log.appendChild(diceDiv);
      } catch(e) { console.error('Dice roll failed:', e); }
    }

    const loadD=document.createElement('div');
    loadD.innerHTML='<div style="text-align:left;margin:6px 0;color:var(--text-dim);font-size:0.78rem"><div class="loading"></div> DM思索中...</div>';
    log.appendChild(loadD);
    log.scrollTop=log.scrollHeight;

    try {
      const dicePayload = needRoll && dr ? { detail: dr.detail, total: dr.total, rolls: dr.rolls, difficulty: diff, critical_success: dr.rolls?.[0] === 20, critical_failure: dr.rolls?.[0] === 1 } : null;
      const res = dicePayload ? await API.sessions.actionWithResult(State.currentSession.id, actionText, dicePayload) : await API.sessions.action(State.currentSession.id, actionText);
      loadD.remove();
      const dmD=document.createElement('div');
      dmD.innerHTML=`<div class="gm-msg-dm"><div class="gm-bubble-dm">${(res.dm_response||'[DM暂时无回应]').replace(/\n/g,'<br>')}</div></div>`;
      log.appendChild(dmD);
      if (res.choices && res.choices.length > 0) this._renderChoices(res.choices, log);
      log.scrollTop=log.scrollHeight;
      State.currentSession = await API.sessions.get(State.currentSession.id);
      if (State.currentCharacter) { State.currentCharacter = await API.characters.get(State.currentCharacter.id); GamePanel._refreshSidebarStats(); }
      this._showStatChanges(res.stat_changes || []);
    } catch(e) { loadD.remove(); log.innerHTML+=`<div style="color:var(--danger);font-size:0.78rem">❌ ${e}</div>`; }
  },

  async sendAction() {
    const input = document.getElementById('gm-input'); if(!input) return;
    const action = input.value.trim(); if(!action) return;
    input.value='';
    const log=document.getElementById('gm-log'); if(!log) return;
    const userD=document.createElement('div'); userD.innerHTML=`<div class="gm-msg-user"><div class="gm-bubble-user">${action.replace(/\n/g,'<br>')}</div></div>`; log.appendChild(userD);
    const loadD=document.createElement('div'); loadD.innerHTML='<div style="text-align:left;margin:6px 0;color:var(--text-dim);font-size:0.78rem"><div class="loading"></div> DM思索中...</div>'; log.appendChild(loadD);
    log.scrollTop=log.scrollHeight;
    try {
      const res = await API.sessions.action(State.currentSession.id, action);
      loadD.remove();
      const dmD=document.createElement('div'); dmD.innerHTML=`<div class="gm-msg-dm"><div class="gm-bubble-dm">${(res.dm_response||'[DM暂时无回应]').replace(/\n/g,'<br>')}</div></div>`; log.appendChild(dmD);
      if (res.choices && res.choices.length > 0) this._renderChoices(res.choices, log);
      log.scrollTop=log.scrollHeight;
      State.currentSession = await API.sessions.get(State.currentSession.id);
      if (State.currentCharacter) { State.currentCharacter = await API.characters.get(State.currentCharacter.id); GamePanel._refreshSidebarStats(); }
      this._showStatChanges(res.stat_changes || []);
    } catch(e) { loadD.remove(); log.innerHTML+=`<div style="color:var(--danger);font-size:0.78rem">❌ ${e}</div>`; }
  },

  _renderChoices(choices, log) {
    const diffColor = (d) => d<=10?'var(--success)':d<=15?'var(--amber-400)':d<=20?'var(--warning)':'var(--danger)';
    const probCalc = (dc) => { if(!dc||dc===0) return {pct:100,label:'无需检定',color:'var(--success)'}; const raw=Math.round((21-dc)/20*100); const p=Math.max(5,Math.min(95,raw)); const c=p>=70?'var(--success)':p>=40?'var(--amber-400)':p>=20?'var(--warning)':'var(--danger)'; return {pct:p,label:`约${p}%成功`,color:c}; };
    const attrIcon = {力量:'💪',敏捷:'🏃',体质:'🛡️',智力:'🧠',感知:'👁️',魅力:'🎭',战斗:'⚔️',无:''};
    const d=document.createElement('div');
    d.style.cssText='margin:8px 0;padding:6px 0;';
    d.innerHTML = `<div style="font-size:0.7rem;color:var(--text-dim);margin-bottom:4px;text-align:center">━━━ 选择你的行动 ━━━</div>`;
    const grid = document.createElement('div');
    grid.style.cssText = 'display:flex;flex-direction:column;gap:5px;';
    choices.forEach(c => {
      const btn=document.createElement('button');
      const diff=c.difficulty||0;
      const icon=attrIcon[c.attribute]||'';
      const prob = probCalc(diff);
      const diffStr = diff ? `DC${diff}` : '';
      const noRoll = c.attribute==='无'||diff===0;
      btn.className='btn btn-secondary choice-btn';
      btn.style.cssText=`text-align:left;justify-content:flex-start;padding:8px 12px;font-size:0.82rem;border-left:3px solid ${noRoll?'var(--text-dim)':diffColor(diff)};white-space:normal;height:auto;`;
      btn.innerHTML=`<span style="flex:1">${icon} <strong>${c.title}</strong>${diffStr?` <span style="font-size:0.68rem;color:${noRoll?'var(--text-dim)':diffColor(diff)}">[${diffStr}]</span>`:''}<br><span style="font-size:0.7rem;color:${prob.color};font-weight:500">${prob.label}</span> <span style="font-size:0.72rem;color:var(--text-dim);font-weight:400">${c.description||''}</span></span>`;
      btn.onclick=async() => {
        grid.querySelectorAll('button').forEach(b=>{b.style.opacity='0.4';b.disabled=true;});
        btn.style.opacity='1'; btn.style.background='var(--shadow-500)';
        await GamePanel.sendChoiceAction(c);
      };
      grid.appendChild(btn);
    });
    d.appendChild(grid);
    const custom = document.createElement('div');
    custom.style.cssText='text-align:center;font-size:0.68rem;color:var(--text-dim);margin-top:6px;font-style:italic';
    custom.textContent='或在下方面板输入你自己的行动...';
    d.appendChild(custom);
    log.appendChild(d);
  },

  _showStatChanges(changes) {
    const notify = document.getElementById('gm-stat-notify'); if(!notify||!changes.length) return;
    const texts = changes.map(c => {
      if (c.type==='gold') return `💰金龙${c.value>=0?'+':''}${c.value}`;
      if (c.type==='silver') return `🪙银鳞${c.value>=0?'+':''}${c.value}`;
      if (c.type==='copper') return `🪙铜爪${c.value>=0?'+':''}${c.value}`;
      if (c.type==='hp') return `❤️生命${c.value>=0?'+':''}${c.value}`;
      if (c.type==='hp_max') return `❤️最大生命+${c.value}`;
      if (c.type==='xp') return `⭐经验+${c.value}`;
      if (c.type==='gain_item') return `📦获得「${c.name}」`;
      if (c.type==='lose_item') return `📦失去「${c.name}」`;
      if (c.type==='quest') return `📜任务「${c.name}」${c.status}`;
      if (c.type==='gain_skill') return `🎯学会技能「${c.name}」Lv.${c.level}`;
      if (c.type==='skill_up') return `🎯技能「${c.name}」升级！`;
      if (c.type==='attr_point') return `⬆️获得${c.value}点属性点！`;
      if (c.type==='sex_encounter') return `💋与「${c.partner}」交欢 ${c.orgasms||0}次高潮`;
      if (c.type==='arousal') return `💋欲望${c.value>=0?'+':''}${c.value}`;
      if (c.type==='level_up') return `🎉 升级！达到Lv.${c.level}！！`;
      return '';
    }).filter(Boolean);
    if (!texts.length) return;
    notify.innerHTML = `<span style="font-weight:600">📊 ${texts.join(' · ')}</span>`;
    notify.style.cssText='padding:6px 10px;background:rgba(200,146,42,0.12);border-radius:6px;font-size:0.74rem;margin:4px 0;opacity:1;transition:opacity 2s';
    setTimeout(() => { notify.style.opacity='0'; setTimeout(()=>{notify.innerHTML='';notify.style.cssText='min-height:20px;padding:2px 0;font-size:0.72rem;color:var(--amber-400)';}, 2000); }, 5000);
  },

  async rollQuick(expr) {
    try { const r = await API.dice.roll(expr); const inp=document.getElementById('gm-input'); if(inp) { const pos=inp.selectionStart||0; const before=inp.value.substring(0,pos); const after=inp.value.substring(pos); inp.value = before + `{{${r.detail}=${r.total}}}` + after; inp.focus(); } } catch(e) {}
  },

  showDicePanel() { const expr=prompt('输入骰子表达式\n例如: 1d20+3, 4d8, 1d100\n\n常用:\nd20=技能/攻击检定\nd6/d8=武器伤害\n3d6=属性检定\nd100=随机判定','1d20'); if(expr) this.rollQuick(expr); },

  async createAndEnter(worldId, charId) {
    await State.loadCharacter(charId);
    State.currentWorld = State.worlds.find(w=>w.id===worldId) || await API.worlds.get(worldId);
    const sess = await API.sessions.create({world_id:worldId, character_id:charId});
    State.currentSession = sess;
    State.navigate('game-terminal');
  },

  async resume(sid) {
    try {
      State.currentSession = await API.sessions.get(sid);
      await this._ensureLoaded();
      State.navigate('game-terminal');
    } catch(e) { State.toast('加载存档失败: '+e,'error'); }
  },

  leave() {
    if(confirm('退出冒险？（会自动存档）')) {
      State.currentSession = null;
      State.navigate('world-lobby');
      State.refresh().then(()=>WorldPanel.render());
    }
  },
};
