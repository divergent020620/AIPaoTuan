const EditorPanel = {
  // ============ WORLD EDITOR ============
  async renderWorld() {
    if (!State.currentWorld) { State.navigate('world-lobby'); return; }
    const w = State.currentWorld;
    window._weData = JSON.parse(JSON.stringify(w));
    document.getElementById('world-editor').innerHTML = `<div class="page-title">✏️ 编辑世界</div>
      <div class="header-actions"><button class="btn btn-primary btn-sm" onclick="EditorPanel._saveWorld()">💾 保存更改</button>
        <button class="btn btn-ghost btn-sm" onclick="State.navigate('world-lobby')">← 返回</button></div>
      <div style="display:flex;gap:14px"><div style="width:150px;flex-shrink:0" id="we-tabs"></div><div style="flex:1" id="we-content"></div></div>`;
    const tabs = [{id:'info',label:'📋 基本信息'},{id:'cosmo',label:'🌌 宇宙观'},{id:'geo',label:'🗺️ 地理'},{id:'history',label:'📜 历史'},{id:'races',label:'🧬 种族'},{id:'cultures',label:'🎭 文化'},{id:'magic',label:'⚡ 魔法'},{id:'religions',label:'⛪ 宗教'},{id:'factions',label:'🏛️ 势力'},{id:'economy',label:'💰 经济'},{id:'cities',label:'🏙️ 城市'},{id:'npcs',label:'👥 NPC'},{id:'raw',label:'🗃️ JSON'}];
    const td=document.getElementById('we-tabs'),cd=document.getElementById('we-content');
    tabs.forEach((t,i)=>{const b=document.createElement('div');b.className=`tab ${i===0?'active':''}`;b.textContent=t.label;b.onclick=()=>{td.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));b.classList.add('active');EditorPanel._renderWESection(t.id,cd);};td.appendChild(b);});
    EditorPanel._renderWESection('info',cd);
  },
  _renderWESection(id,container) {
    const d=window._weData; let h='';
    switch(id) {
      case 'info': h=this._weInput('世界名称','we-name',d.name||'');h+=this._weInput('种子词','we-seed',d.seed||'');h+=this._weInput('跑团类型','we-genre',d.generation_params?.genre||''); break;
      case 'cosmo': h=this._weTextarea('创世起源','we-origin',d.cosmology?.universe_origin||'');h+=this._weJSON('位面列表',d.cosmology?.planes_of_existence||[],'we-planes'); break;
      case 'geo': h=this._weJSON('大陆及区域 (完整JSON)','we-geo',d.geography?.continents||[]); break;
      case 'history': h=this._weJSON('历史时间线','we-hist',d.history_timeline||[]); break;
      case 'races': h=this._weJSON('种族列表','we-races',d.races||[]); break;
      case 'cultures': h=this._weJSON('文化列表','we-cults',d.cultures||[]); break;
      case 'magic': h=this._weInput('魔法体系','we-mname',d.magic_system?.name||'');h+=this._weInput('魔力来源','we-mana',d.magic_system?.mana_system||'');h+=this._weJSON('魔法学派','we-mtypes',d.magic_system?.types||[]); break;
      case 'religions': h=this._weJSON('宗教列表','we-rels',d.religions||[]); break;
      case 'factions': h=this._weJSON('势力列表','we-facs',d.factions||[]); break;
      case 'economy': h=this._weJSON('经济系统','we-econ',d.economy||{}); break;
      case 'cities': h=this._weJSON('城市列表','we-cities',d.cities||[]); break;
      case 'npcs': h=this._weJSON('NPC列表','we-npcs',d.npcs||[]); break;
      case 'raw': h=`<textarea id="we-raw" style="min-height:500px;font-family:monospace;font-size:0.72rem">${JSON.stringify(d,null,2)}</textarea>`; break;
    }
    container.innerHTML=`<div class="card card-glass" style="min-height:300px;max-height:70vh;overflow-y:auto">${h||'<p style="color:var(--text-dim)">此分类暂无数据</p>'}</div>`;
  },
  _weInput(label,id,val){return`<div class="form-group"><label>${label}</label><input id="${id}" value="${TR._esc(val)}"></div>`;},
  _weTextarea(label,id,val){return`<div class="form-group"><label>${label}</label><textarea id="${id}" style="min-height:80px">${TR._esc(val)}</textarea></div>`;},
  _weJSON(label,data,id){return`<div class="form-group"><label>${label}</label><textarea id="${id}" style="min-height:200px;font-family:monospace;font-size:0.72rem">${JSON.stringify(data,null,2)}</textarea></div>`;},
  async _saveWorld() {
    const d=window._weData;
    const raw=document.getElementById('we-raw');
    if(raw){try{Object.assign(d,JSON.parse(raw.value));}catch(e){State.toast('JSON格式错误','error');return;}}else{
      const name=document.getElementById('we-name'); if(name)d.name=name.value;
      const seed=document.getElementById('we-seed'); if(seed)d.seed=seed.value;
      const origin=document.getElementById('we-origin'); if(origin&&d.cosmology)d.cosmology.universe_origin=origin.value;
      const mname=document.getElementById('we-mname'); if(mname&&d.magic_system)d.magic_system.name=mname.value;
      this._saveJSONField('we-planes',v=>{d.cosmology=d.cosmology||{};d.cosmology.planes_of_existence=v;});
      this._saveJSONField('we-geo',v=>{d.geography=d.geography||{};d.geography.continents=v;});
      ['we-hist','we-races','we-cults','we-mtypes','we-rels','we-facs','we-cities','we-npcs'].forEach(id=>{
        const k={['we-hist']:'history_timeline',['we-races']:'races',['we-cults']:'cultures',['we-mtypes']:'magic_system.types',['we-rels']:'religions',['we-facs']:'factions',['we-cities']:'cities',['we-npcs']:'npcs'}[id];
        this._saveJSONField(id,v=>{if(k.includes('.')){const[o,f]=k.split('.');d[o]=d[o]||{};d[o][f]=v;}else d[k]=v;});
      });
      this._saveJSONField('we-econ',v=>{d.economy=v;});
    }
    try{await API.worlds.update(State.currentWorld.id,d);State.currentWorld=await API.worlds.get(State.currentWorld.id);State.toast('世界已保存');}catch(e){State.toast('保存失败: '+e,'error');}
  },
  _saveJSONField(id,setter){const el=document.getElementById(id);if(!el)return;try{setter(JSON.parse(el.value));}catch(e){};},

  // ============ CHARACTER EDITOR ============
  async renderCharacter() {
    if (!State.currentCharacter) { State.navigate('character-lobby'); return; }
    const c = State.currentCharacter;
    window._ceData = JSON.parse(JSON.stringify(c));
    document.getElementById('character-editor').innerHTML = `<div class="page-title">✏️ 编辑角色</div>
      <div class="header-actions"><button class="btn btn-primary btn-sm" onclick="EditorPanel._saveCharacter()">💾 保存更改</button><button class="btn btn-ghost btn-sm" onclick="State.navigate('character-lobby')">← 返回</button></div>
      <div style="display:flex;gap:14px"><div style="width:150px;flex-shrink:0" id="ce-tabs"></div><div style="flex:1" id="ce-content"></div></div>`;
    const tabs = [{id:'identity',label:'🆔 身份'},{id:'body',label:'📐 身体'},{id:'sex_char',label:'🔥 性特征'},{id:'sexuality',label:'💕 性向/性癖'},{id:'sex_hist',label:'📝 性史'},{id:'attrs',label:'⚔️ 属性'},{id:'skills',label:'🎯 技能'},{id:'inventory',label:'🎒 装备'},{id:'wallet',label:'💰 金钱'},{id:'relationships',label:'💑 关系'},{id:'raw',label:'🗃️ JSON'}];
    const td=document.getElementById('ce-tabs'),cd=document.getElementById('ce-content');
    tabs.forEach((t,i)=>{const b=document.createElement('div');b.className=`tab ${i===0?'active':''}`;b.textContent=t.label;b.onclick=()=>{td.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));b.classList.add('active');EditorPanel._renderCESection(t.id,cd);};td.appendChild(b);});
    EditorPanel._renderCESection('identity',cd);
  },
  _renderCESection(id,container) {
    const d=window._ceData; let h=''; const i=d.identity||{}, b=d.body||{}, sx=d.sexuality||{}, sh=d.sexual_history||{}, a=d.attributes||{};
    switch(id) {
      case 'identity':
        h=this._ceInput('角色名称','ce-name',d.name||''); h+=this._ceInput('称号','ce-title',d.title||'');
        h+=`<div class="editor-grid">${this._ceSelect('种族','ce-race',TR.race,i.race||'human')}${this._ceSelect('性别','ce-gender',TR.gender,i.gender||'female')}</div>`;
        h+=`<div class="editor-grid-3">${this._ceInputNum('年龄','ce-age',i.age||25)}${this._ceInputNum('外观年龄','ce-appage',i.apparent_age||25)}</div>`;
        h+=this._ceInput('出身地','ce-birth',i.birthplace||''); h+=this._ceInput('背景','ce-bg',i.background||'');
        h+=this._ceTextarea('外貌描述','ce-appearance',i.appearance||'',4); h+=this._ceInput('声音风格','ce-voice',i.voice_style||'');
        h+=this._ceTextarea('秘密','ce-secret',i.secret||'',3);
        h+=this._ceTags('性格特征',i.personality_traits||[],'ce-traits'); h+=this._ceTags('缺陷',i.flaws||[],'ce-flaws');
        h+=this._ceTags('理想',i.ideals||[],'ce-ideals'); h+=this._ceTags('羁绊',i.bonds||[],'ce-bonds'); break;
      case 'body':
        h=`<div class="editor-grid-3">${this._ceInputNum('身高(cm)','ce-height',b.height_cm||170)}${this._ceInputNum('体重(kg)','ce-weight',b.weight_kg||60)}</div>`;
        h+=`<div class="editor-grid-3">${this._ceInputNum('胸围(cm)','ce-bust',b.measurements?.bust_cm||0)}${this._ceInputNum('腰围(cm)','ce-waist',b.measurements?.waist_cm||0)}${this._ceInputNum('臀围(cm)','ce-hip',b.measurements?.hip_cm||0)}</div>`;
        h+=this._ceInput('罩杯','ce-cup',b.measurements?.cup_size||''); h+=this._ceInput('体型','ce-btype',b.body_type||'');
        h+=this._ceInput('肤色','ce-skin',b.skin_tone||''); h+=this._ceInput('发色','ce-hair',b.hair_color||'');
        h+=this._ceInput('发型','ce-hairstyle',b.hair_style||''); h+=this._ceInput('瞳色','ce-eyes',b.eye_color||'');
        h+=this._ceTags('特殊标记',b.distinguishing_marks||[],'ce-marks'); h+=this._ceTags('私密穿孔',b.intimate_piercings||[],'ce-piercings');
        h+=this._ceTextarea('私密装扮描述','ce-grooming',JSON.stringify(b.grooming||{}),3); break;
      case 'sex_char':
        const sc=b.sexual_characteristics||{}; const gd=sc.genital_details||{};
        h=this._ceTextarea('乳房/胸部描述','ce-brdesc',sc.breasts?.description||'',3);
        h+=this._ceTextarea('臀部描述','ce-butdesc',sc.buttocks?.description||'',3);
        h+=this._ceTextarea('腰部描述','ce-waistdesc',sc.waist?.description||'',3);
        h+=this._ceTextarea('大腿描述','ce-legdesc',sc.legs?.description||'',3);
        h+=this._ceSelect('性器官类型','ce-gtype',{'natural_female':'自然女性','natural_male':'自然男性','futanari':'扶他','both':'双性','none':'无','magical_transformable':'可变形'},gd.type||'natural_female');
        h+=this._ceInput('紧致度描述','ce-tight',gd.tightness||'');
        h+=this._ceInputNum('敏感度(1-10)','ce-gsens',gd.sensitivity||5);
        h+=this._ceTextarea('性器官特殊描述','ce-gspec',gd.special||'',3);
        h+=this._ceInputNum('性伴侣总数','ce-virgin-bodycount',sh.total_partners||0);
        h+=this._ceInputNum('初夜年龄','ce-firstage',sh.virginity_details?.age||0); break;
      case 'sexuality':
        h=this._ceSelect('性取向','ce-orient',{'heterosexual':'异性恋','homosexual':'同性恋','bisexual':'双性恋','pansexual':'泛性恋','asexual':'无性恋'},sx.orientation||'bisexual');
        h+=`<div class="form-group"><label>性欲强度 (${sx.libido||5}/10)</label><input type="range" min="1" max="10" value="${sx.libido||5}" id="ce-libido" oninput="this.previousElementSibling.textContent='性欲强度 ('+this.value+'/10)'"></div>`;
        h+=this._ceSelect('主导倾向','ce-dom',{'dom':'支配(Dom)','sub':'臣服(Sub)','switch':'切换(Switch)','dom_lean':'偏Dom','sub_lean':'偏Sub'},sx.dominance||'switch');
        h+=this._ceTextarea('主导倾向描述','ce-domdesc',sx.dominance_details||'',3);
        h+=`<div class="form-group"><label>性癖列表</label><div id="ce-kinks" style="display:flex;flex-wrap:wrap;gap:2px">${(sx.kinks||[]).map(k=>`<span class="kink-tag">${k.name||k} <input type="range" min="1" max="10" value="${k.intensity||5}" style="width:40px;height:12px;padding:0" title="强度:${k.intensity||5}"><button onclick="this.parentElement.remove()">×</button></span>`).join('')}</div><div style="display:flex;gap:4px;margin-top:4px"><input id="ce-newkink" placeholder="添加新性癖..."><button class="btn btn-secondary btn-sm" onclick="EditorPanel._addKink()">+</button></div></div>`;
        h+=this._ceTags('界限/反感',sx.limits||[],'ce-limits'); h+=this._ceTags('迷恋点',sx.fetishes||[],'ce-fetish');
        h+=this._ceTextarea('高潮特征描述','ce-orgdesc',sx.orgasm_characteristics?.description||'',3);
        h+=this._ceInputNum('平均每次高潮次数','ce-orgavg',sx.orgasm_characteristics?.average_per_session||3);
        h+=this._ceInputNum('最高高潮记录','ce-orgmax',sx.orgasm_characteristics?.max_recorded||5); break;
      case 'sex_hist':
        h=this._ceInputNum('总交欢次数','ce-totenc',sh.total_encounters||0); h+=this._ceInputNum('总伴侣数','ce-totpart',sh.total_partners||0);
        h+=this._ceInputNum('最长干涸期(天)','ce-dry',sh.longest_dry_spell_days||0);
        h+=this._ceTextarea('性爱历史日志 (JSON)','ce-enclog',JSON.stringify(sh.encounter_log||[],null,2),12); break;
      case 'attrs':
        h=`<div class="editor-grid">`; Object.entries(TR.attrL).forEach(([k,lbl])=>{h+=`<div class="stat-row"><label>${lbl}</label><input id="ce-a-${k}" type="number" min="1" max="30" value="${a[k]||10}"></div>`;});
        const dl=d.derived_stats||{}; h+=`</div><hr><div class="editor-grid">${this._ceInputNum('当前生命','ce-hpcur',dl.current_hp||20)}${this._ceInputNum('最大生命','ce-hpmax',dl.max_hp||20)}${this._ceInputNum('护甲等级','ce-ac',dl.armor_class||10)}</div>`; break;
      case 'skills': h=`<div class="form-group"><label>技能列表</label></div>`; (d.skills||[]).forEach((s,n)=>{h+=`<div class="skill-row"><input class="skill-name" value="${TR._esc(s.name||'')}" placeholder="技能名"><select class="skill-attr" style="width:75px">${Object.keys(TR.attrL).map(k=>`<option value="${k}" ${s.attribute===k?'selected':''}>${TR.attrL[k]}</option>`).join('')}</select><select style="width:80px">${Object.entries(TR.skillCat).map(([k,v])=>`<option value="${k}" ${s.category===k?'selected':''}>${v}</option>`).join('')}</select><input type="range" min="1" max="10" value="${s.level||1}" oninput="this.nextElementSibling.textContent=this.value"><span style="width:18px;text-align:center;font-size:0.72rem">${s.level||1}</span><button class="btn btn-danger btn-sm" style="font-size:0.65rem;padding:1px 4px" onclick="this.parentElement.remove()">×</button></div>`;}); h+=`<button class="btn btn-secondary btn-sm" style="margin-top:4px" onclick="EditorPanel._addSkill(this)">+ 添加技能</button>`; break;
      case 'inventory':
        const eq=d.inventory?.equipped||{};
        h=`<div class="section-title" style="font-size:0.85rem">已装备</div><div class="editor-grid">${this._ceInput('主手武器','ce-eq-mh',eq.main_hand?.name||'')}${this._ceInput('副手武器','ce-eq-oh',eq.off_hand?.name||'')}${this._ceInput('护甲','ce-eq-arm',eq.armor?.name||'')}</div>`;
        h+=`<div class="section-title" style="font-size:0.85rem;margin-top:8px">背包物品</div>`; (d.inventory?.backpack||[]).forEach((item,n)=>{h+=`<div class="item-row"><input style="flex:2" value="${TR._esc(item.name||'')}" placeholder="名称"><input style="width:80px" value="${TR._esc(item.type||'')}" placeholder="类型"><input style="width:50px" type="number" value="${item.qty||1}"><input style="flex:3" value="${TR._esc(item.effect||'')}" placeholder="效果描述"><button class="btn btn-danger btn-sm" style="font-size:0.65rem;padding:1px 4px" onclick="this.parentElement.remove()">×</button></div>`;}); h+=`<button class="btn btn-secondary btn-sm" style="margin-top:4px" onclick="EditorPanel._addItem(this)">+ 添加物品</button>`; break;
      case 'wallet':
        const wl=d.wallet||{}; h=`<div class="editor-grid-3">${this._ceInputNum('金龙币','ce-gold',wl.gold_dragon||0)}${this._ceInputNum('银鳞币','ce-silver',wl.silver_scale||0)}${this._ceInputNum('铜爪币','ce-copper',wl.copper_claw||0)}</div>`; break;
      case 'relationships':
        h=`<div class="section-title" style="font-size:0.85rem">NPC关系</div>`; (d.relationships?.npcs||[]).forEach((r,n)=>{h+=`<div class="rel-row"><div class="editor-grid"><div class="form-group"><label>名称</label><input value="${TR._esc(r.name||'')}"></div><div class="form-group"><label>关系类型</label><select><option ${r.type==='ally'?'selected':''}>盟友</option><option ${r.type==='hostile'?'selected':''}>敌对</option><option ${r.type==='neutral'?'selected':''}>中立</option></select></div></div><div class="editor-grid-3"><div class="stat-row"><label>好感</label><input type="number" value="${r.affection||0}"></div><div class="stat-row"><label>信任</label><input type="number" value="${r.trust||0}"></div><div class="stat-row"><label>性张力</label><input type="number" value="${r.sexual_tension||0}"></div></div><button class="btn btn-danger btn-sm" style="margin-top:4px" onclick="this.parentElement.remove()">删除此关系</button></div>`;}); break;
      case 'raw': h=`<textarea id="ce-raw" style="min-height:500px;font-family:monospace;font-size:0.72rem">${JSON.stringify(d,null,2)}</textarea>`; break;
    }
    container.innerHTML=`<div class="card card-glass" style="min-height:300px;max-height:70vh;overflow-y:auto">${h||'<p style="color:var(--text-dim)">此分类暂无数据</p>'}</div>`;
  },
  _ceInput(label,id,val){return`<div class="form-group"><label>${label}</label><input id="${id}" value="${TR._esc(val)}"></div>`;},
  _ceTextarea(label,id,val,rows){return`<div class="form-group"><label>${label}</label><textarea id="${id}" style="min-height:${rows*24}px">${TR._esc(val)}</textarea></div>`;},
  _ceInputNum(label,id,val,type='number'){return`<div class="form-group"><label>${label}</label><input id="${id}" type="${type}" value="${val||0}"></div>`;},
  _ceSelect(label,id,options,current){let o='';Object.entries(options).forEach(([k,v])=>{o+=`<option value="${k}" ${k===current?'selected':''}>${v}</option>`;});return`<div class="form-group"><label>${label}</label><select id="${id}">${o}</select></div>`;},
  _ceTags(label,arr,id){return`<div class="form-group"><label>${label}</label><div id="${id}" style="display:flex;flex-wrap:wrap;gap:2px">${arr.map(v=>`<span class="tag tag-amber" style="cursor:pointer" onclick="this.remove()">${TR._esc(v)}</span>`).join('')}</div><div style="display:flex;gap:4px;margin-top:4px"><input id="${id}-new" placeholder="添加..."><button class="btn btn-secondary btn-sm" onclick="EditorPanel._addTag('${id}')">+</button></div></div>`;},
  _addTag(id){const inp=document.getElementById(id+'-new');if(!inp||!inp.value.trim())return;const d=document.getElementById(id);const s=document.createElement('span');s.className='tag tag-amber';s.style.cursor='pointer';s.textContent=inp.value.trim();s.onclick=()=>s.remove();d.appendChild(s);inp.value='';},
  _addKink(){const inp=document.getElementById('ce-newkink');if(!inp||!inp.value.trim())return;const d=document.getElementById('ce-kinks');const s=document.createElement('span');s.className='kink-tag';s.innerHTML=`${inp.value.trim()} <input type="range" min="1" max="10" value="5" style="width:40px;height:12px;padding:0" title="强度:5"><button onclick="this.parentElement.remove()">×</button>`;d.appendChild(s);inp.value='';},
  _addSkill(btn){const row=document.createElement('div');row.className='skill-row';row.innerHTML=`<input class="skill-name" value="" placeholder="技能名"><select class="skill-attr" style="width:75px">${Object.keys(TR.attrL).map(k=>`<option value="${k}">${TR.attrL[k]}</option>`).join('')}</select><select style="width:80px">${Object.entries(TR.skillCat).map(([k,v])=>`<option value="${k}">${v}</option>`).join('')}</select><input type="range" min="1" max="10" value="1" oninput="this.nextElementSibling.textContent=this.value"><span style="width:18px;text-align:center;font-size:0.72rem">1</span><button class="btn btn-danger btn-sm" style="font-size:0.65rem;padding:1px 4px" onclick="this.parentElement.remove()">×</button>`;btn.parentElement.insertBefore(row,btn);},
  _addItem(btn){const row=document.createElement('div');row.className='item-row';row.innerHTML=`<input style="flex:2" value="" placeholder="名称"><input style="width:80px" value="" placeholder="类型"><input style="width:50px" type="number" value="1"><input style="flex:3" value="" placeholder="效果描述"><button class="btn btn-danger btn-sm" style="font-size:0.65rem;padding:1px 4px" onclick="this.parentElement.remove()">×</button>`;btn.parentElement.insertBefore(row,btn);},

  async _saveCharacter() {
    const d=window._ceData;
    const raw=document.getElementById('ce-raw');
    if(raw){try{Object.assign(d,JSON.parse(raw.value));}catch(e){State.toast('JSON格式错误','error');return;}}else{
      const name=document.getElementById('ce-name'); if(name)d.name=name.value;
      const title=document.getElementById('ce-title'); if(title)d.title=title.value;
      const i=d.identity||{};const race=document.getElementById('ce-race'); if(race)i.race=race.value;
      const gender=document.getElementById('ce-gender'); if(gender)i.gender=gender.value;
      ['ce-age','ce-appage','ce-height','ce-weight','ce-bust','ce-waist','ce-hip','ce-totenc','ce-totpart','ce-gold','ce-silver','ce-copper'].forEach(id=>{const el=document.getElementById(id);if(!el)return;const v=parseInt(el.value)||0;});
      const elNames={'ce-name':v=>d.name=v,'ce-title':v=>d.title=v,'ce-age':v=>{d.identity=d.identity||{};d.identity.age=v;}};
      document.querySelectorAll('#ce-content input[id], #ce-content textarea[id]').forEach(el=>{
        if(el.id.startsWith('ce-a-')){const k=el.id.replace('ce-a-','');d.attributes=d.attributes||{};d.attributes[k]=parseInt(el.value)||10;}
        else if(el.id==='ce-hpcur'){d.derived_stats=d.derived_stats||{};d.derived_stats.current_hp=parseInt(el.value)||20;}
        else if(el.id==='ce-hpmax'){d.derived_stats=d.derived_stats||{};d.derived_stats.max_hp=parseInt(el.value)||20;}
        else if(el.id==='ce-ac'){d.derived_stats=d.derived_stats||{};d.derived_stats.armor_class=parseInt(el.value)||10;}
        else if(el.id==='ce-gold'){d.wallet=d.wallet||{};d.wallet.gold_dragon=parseInt(el.value)||0;}
        else if(el.id==='ce-silver'){d.wallet=d.wallet||{};d.wallet.silver_scale=parseInt(el.value)||0;}
        else if(el.id==='ce-copper'){d.wallet=d.wallet||{};d.wallet.copper_claw=parseInt(el.value)||0;}
      });
    }
    try{await API.characters.update(State.currentCharacter.id,d);State.currentCharacter=await API.characters.get(State.currentCharacter.id);State.toast('角色已保存');}catch(e){State.toast('保存失败: '+e,'error');}
  },
};
