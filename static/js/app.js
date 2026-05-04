const TR = {
  race: {random:'🎲 随机',human:'人类',shadow:'影族',dragonborn:'龙裔',elf:'精灵',dwarf:'矮人',orc:'兽人',succubus:'魅魔',vampire:'吸血鬼',lycan:'狼人',construct:'机关人',sea:'海族',faerie:'妖精',undead:'不死族',angel:'天使'},
  gender: {random:'🎲 随机',female:'女',male:'男',futanari:'双性',none:'无性'},
  style: {balanced:'全能均衡',combat:'⚔️ 战斗向',social:'💬 社交向',erotic:'💋 情色向'},
  attrL: {strength:'💪 力量',dexterity:'🏃 敏捷',constitution:'🛡️ 体质',intelligence:'🧠 智力',wisdom:'👁️ 感知',charisma:'🎭 魅力',luck:'🍀 运气',sexual_stamina:'🔋 性耐力',sexual_technique:'🎯 性技巧',seduction:'💋 诱惑力'},
  skillCat: {stealth:'潜行',combat:'战斗',thievery:'盗窃',social:'社交',magic:'魔法',crafting:'制造',perception:'观察',sexual:'🛏️ 床技',sexual_social:'💋 性社交',sexual_magic:'✨ 性魔法'},
  genderIcons: {'女':'♀️','男':'♂️','双性':'⚤','无性':'○','':'👤'},
  _esc(s){return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');},
};

const App = {
  async init() {
    await State.refresh();
    State.navigate('world-lobby');
    try { const h = await API.admin.health(); if (!h.api_configured) this.showSetup(); } catch(e) {}
  },
  showSetup() {
    document.getElementById('world-lobby').innerHTML = `<div class="card card-glass" style="max-width:500px;margin:60px auto;text-align:center"><h2 style="color:var(--amber-400);margin-bottom:16px">⚙️ 初始设置</h2><p style="color:var(--text-dim);margin-bottom:16px">首次使用需要在 .env 文件中配置 DEEPSEEK_API_KEY</p><input id="setup-key" placeholder="输入你的 DeepSeek API Key"><br/><button class="btn btn-primary" onclick="App.saveApiKey()" style="margin-top:8px">保存密钥</button></div>`;
  },
  async saveApiKey() {
    const k = document.getElementById('setup-key').value.trim(); if(!k)return;
    await API.admin.updateConfig({deepseek:{model:'deepseek-v4-flash',max_tokens:8192,temperature:0.8,api_key:k}});
    State.toast('密钥已保存！请重启服务端生效');
  },
  async renderPanel(id) {
    switch(id) {
      case 'world-lobby': WorldPanel.render(); break;
      case 'world-generator': WorldPanel.renderGenerator(); break;
      case 'world-editor': EditorPanel.renderWorld(); break;
      case 'character-lobby': CharPanel.renderLobby(); break;
      case 'character-generator': CharPanel.renderGenerator(); break;
      case 'character-editor': EditorPanel.renderCharacter(); break;
      case 'game-terminal': await GamePanel.render(); break;
      case 'settings': SettingsPanel.render(); break;
    }
  },
  async startGame(worldId) {
    await State.loadWorld(worldId);
    const chars = State.characters.filter(c => c.world_id === worldId);
    if (chars.length===0) { State.navigate('character-generator'); State.toast('请先为这个世界创建一个角色','error'); return; }
    if (chars.length===1) { await GamePanel.createAndEnter(worldId, chars[0].id); return; }
    let h = '<div style="max-width:400px;margin:100px auto"><h3>选择角色</h3><div style="display:flex;flex-direction:column;gap:8px;margin:16px 0">';
    chars.forEach(c=>{ h+=`<button class="btn btn-secondary" onclick="GamePanel.createAndEnter('${worldId}','${c.id}')">🧝 ${c.name} Lv.${c.progression?.level||1}</button>`; });
    h+='</div></div>'; document.getElementById('world-lobby').innerHTML = h;
  },
};
document.addEventListener('DOMContentLoaded', () => App.init());
