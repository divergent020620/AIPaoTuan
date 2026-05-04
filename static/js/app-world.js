const WorldPanel = {
  render() {
    const p = document.getElementById('world-lobby');
    const sessions = State.sessions || [];
    p.innerHTML = `<div class="page-title">🌍 世界大厅</div>
      <div class="header-actions"><button class="btn btn-primary btn-lg" onclick="State.navigate('world-generator')">+ 创造新世界</button></div>
      ${sessions.length ? `<div class="section-title" style="margin-top:8px">📖 继续冒险</div><div class="card-grid" id="continue-grid"></div>` : ''}
      <div class="section-title" style="margin-top:12px">🗺️ 所有世界</div>
      <div class="card-grid" id="world-grid"></div>`;
    if (sessions.length) {
      const cg = document.getElementById('continue-grid');
      sessions.filter(s=>s.status==='active').slice(0,3).forEach(s=>{
        const d = document.createElement('div'); d.className='card card-glass'; d.style.borderLeft='3px solid var(--amber-500)';
        d.innerHTML=`<div style="font-size:0.95rem;font-weight:600;color:var(--amber-300)">📖 ${s.location||'冒险中'} · ${s.chapter||'第一章'}</div>
          <div style="font-size:0.72rem;color:var(--text-dim)">${s.updated_at?.slice(0,10)||''}</div>
          <button class="btn btn-primary btn-sm" style="margin-top:6px" onclick="GamePanel.resume('${s.id}')">▶ 继续冒险</button>`;
        cg.appendChild(d);
      });
    }
    this._renderGrid();
  },
  _renderGrid() {
    const wg = document.getElementById('world-grid');
    if (!wg) return;
    if (!State.worlds.length) { wg.innerHTML='<div class="card card-glass" style="text-align:center;padding:40px"><p style="color:var(--text-dim)">还没有世界，点击上方按钮创建一个吧 🎲</p></div>'; return; }
    wg.innerHTML='';
    State.worlds.forEach(w => {
      const d=document.createElement('div'); d.className='card card-glass';
      const genre=State.genreTemplates?.genres?.find(g=>g.id===(w.genre||''));
      d.innerHTML=`<div style="font-size:1.1rem;font-weight:600;color:var(--amber-300)">${(genre?.icon||'🌍')} ${w.name}</div>
        <div style="font-size:0.75rem;color:var(--text-dim);margin-bottom:6px">${genre?.name||w.genre||''} · ${w.character_count||0}个角色</div>
        <div style="display:flex;gap:5px;flex-wrap:wrap">
          <button class="btn btn-primary btn-sm" onclick="App.startGame('${w.id}')">▶ 开始</button>
          <button class="btn btn-secondary btn-sm" onclick="State.loadWorld('${w.id}').then(()=>State.navigate('world-editor'))">✏️ 编辑</button>
          <button class="btn btn-danger btn-sm" onclick="if(confirm('确定删除这个世界？')){API.worlds.delete('${w.id}');State.refresh().then(()=>WorldPanel.render())}">🗑️</button></div>`;
      wg.appendChild(d);
    });
  },
  renderGenerator() {
    document.getElementById('world-generator').innerHTML=`<div class="page-title">🌍 创造新世界</div><div class="card card-glass"><div class="section-title">🏷️ 跑团类型</div><div id="genre-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(135px,1fr));gap:6px;margin-bottom:12px"></div>
      <div style="margin-bottom:12px"><label>种子词 <span style="font-size:0.7rem;color:var(--text-dim)">相同种子+相同参数=完全相同世界</span></label><div style="display:flex;gap:8px"><input id="gen-seed" placeholder="留空则随机生成"><button class="btn btn-secondary btn-sm" onclick="document.getElementById('gen-seed').value=Math.random().toString(36).substring(2,10).toUpperCase()">🎲随机</button></div></div>
      <div id="gen-sliders" class="card" style="background:var(--shadow-800)"><div class="section-title" style="font-size:0.9rem">⚙️ 世界参数</div></div>
      <div id="gen-toggles" class="card" style="background:var(--shadow-800);margin-top:8px"><div class="section-title" style="font-size:0.9rem">🔘 世界标志</div></div>
      <div style="display:flex;gap:8px;margin-top:12px"><button class="btn btn-secondary" onclick="WorldPanel.preview()">🔍 预览</button><button class="btn btn-primary btn-lg" onclick="WorldPanel.generate()" style="flex:1">✨ 生成世界</button></div>
      <div id="gen-preview" style="margin-top:12px"></div></div>`;
    const genres=State.genreTemplates?.genres||[]; let sel='high_fantasy';
    const gg=document.getElementById('genre-grid');
    genres.forEach(g=>{const b=document.createElement('button');b.className=`btn btn-sm ${g.id===sel?'btn-primary':'btn-secondary'}`;b.textContent=`${g.icon||''} ${g.name}`;b.onclick=()=>{sel=g.id;gg.querySelectorAll('button').forEach(x=>x.className='btn btn-sm btn-secondary');b.className='btn btn-sm btn-primary';WorldPanel._updateSliders(g.id);};gg.appendChild(b);});
    WorldPanel._updateSliders(sel);
  },
  _updateSliders(genre) {
    const def=State.genreTemplates?.slider_defaults?.[genre]||{};
    const labels={world_scale:'世界规模',magic_density:'魔法浓度',technology_level:'科技水平',conflict_intensity:'冲突强度',mystery_depth:'神秘深度',moral_complexity:'道德灰度',horror_level:'恐怖程度',political_complexity:'政治复杂度',romance_density:'浪漫密度',erotic_density:'情色密度',absurdity:'荒诞程度'};
    let h='<div class="section-title" style="font-size:0.9rem">⚙️ 世界参数</div>';
    Object.entries(labels).forEach(([k,v])=>{const val=def[k]||5;h+=`<div class="slider-group"><label>${v}</label><input type="range" min="1" max="10" value="${val}" id="slider-${k}" oninput="document.getElementById('sv-${k}').textContent=this.value"><span class="val" id="sv-${k}">${val}</span></div>`;});
    document.getElementById('gen-sliders').innerHTML=h;
    const toggles={gods_exist:'众神存在且活跃',dragons_exist:'龙族存在',undead_exist:'亡灵存在',elder_beings:'远古存在者',sentient_monsters:'有知觉的怪物',magic_is_common:'魔法是常识',sexual_magic_exists:'情色魔法存在',slavery_exists:'奴隶制度存在',time_travel:'时间旅行',parallel_dimensions:'平行维度'};
    let th='<div class="section-title" style="font-size:0.9rem">🔘 世界标志</div>';
    Object.entries(toggles).forEach(([k,v])=>{th+=`<label style="display:inline-flex;align-items:center;gap:4px;margin:4px 10px 4px 0"><input type="checkbox" id="toggle-${k}" ${k!=='time_travel'&&k!=='parallel_dimensions'?'checked':''}>${v}</label>`;});
    document.getElementById('gen-toggles').innerHTML=th;
    document.getElementById('gen-sliders').dataset.genre=genre;
  },
  _getParams() {
    const genre=document.getElementById('gen-sliders').dataset.genre||'high_fantasy';
    const sliders={};document.querySelectorAll('#gen-sliders input[type=range]').forEach(s=>{sliders[s.id.replace('slider-','')]=parseInt(s.value);});
    const toggles={};document.querySelectorAll('#gen-toggles input[type=checkbox]').forEach(c=>{toggles[c.id.replace('toggle-','')]=c.checked;});
    return {seed_word:document.getElementById('gen-seed').value.trim()||'',genre,sub_genre:'',sliders,toggle_flags:toggles};
  },
  async preview() {
    const p=this._getParams();
    try{const r=await API.worlds.generatePreview(p.seed_word||'preview',p.genre);document.getElementById('gen-preview').innerHTML=`<div class="card" style="border-color:var(--amber-500)"><strong>预览：</strong>${r.summary}</div>`;}catch(e){State.toast('预览失败: '+e,'error');}
  },
  async generate() {
    const params=this._getParams();const preview=document.getElementById('gen-preview');
    preview.innerHTML='<div class="card" style="text-align:center"><div class="loading"></div> 正在生成世界...这可能需要几十秒</div>';
    try{const w=await API.worlds.generate(params);
      preview.innerHTML=`<div class="card" style="border-color:var(--amber-500)"><strong>✅ 世界生成成功！</strong><br>名称：${w.name}<br>大陆：${w.geography?.continents?.length||0} · 种族：${w.races?.length||0} · 势力：${w.factions?.length||0} · 城市：${w.cities?.length||0}<br>
        <button class="btn btn-primary btn-sm" style="margin-top:8px" onclick="State.navigate('world-lobby');State.refresh().then(()=>WorldPanel.render())">返回世界大厅</button>
        <button class="btn btn-secondary btn-sm" style="margin-top:8px" onclick="State.loadWorld('${w.id}').then(()=>State.navigate('world-editor'))">编辑世界</button></div>`;
      await State.refresh();
    }catch(e){preview.innerHTML=`<div class="card" style="border-color:var(--danger)">❌ 生成失败: ${e}</div>`;}
  },
};
