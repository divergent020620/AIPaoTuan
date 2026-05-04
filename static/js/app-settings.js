const SettingsPanel = {
  async render() {
    const p=document.getElementById('settings');
    try{ const cfg=await API.admin.config();
      p.innerHTML=`<div class="page-title">⚙️ 设置</div><div class="card card-glass" style="max-width:560px">
        <div class="section-title">🤖 AI 模型配置</div>
        <div class="form-group"><label>模型名称</label>
          <select id="set-model" style="width:100%">
            <option value="deepseek-v4-flash" ${(cfg.deepseek?.model||'deepseek-v4-flash')==='deepseek-v4-flash'?'selected':''}>deepseek-v4-flash (快速模式·推荐)</option>
            <option value="deepseek-v4-pro" ${cfg.deepseek?.model==='deepseek-v4-pro'?'selected':''}>deepseek-v4-pro (深度推理模式)</option>
          </select>
          <small style="color:var(--text-dim);font-size:0.7rem">flash: 非思考模式·快且便宜 | pro: 思考模式·深度推理但更贵</small></div>
        <div class="editor-grid"><div class="form-group"><label>Max Tokens (单次回复最大长度)</label><input id="set-tokens" type="number" min="256" max="131072" value="${cfg.deepseek?.max_tokens||32768}"><small style="color:var(--text-dim);font-size:0.7rem">推荐32768。需要足够叙事+抉择块</small></div>
        <div class="form-group"><label>Temperature (创意度 0~2)</label><input id="set-temp" type="number" step="0.1" min="0" max="2" value="${cfg.deepseek?.temperature||0.8}"><small style="color:var(--text-dim);font-size:0.7rem">0=严谨单调 · 1=天马行空 · 推荐0.7~0.9</small></div></div>
        <div class="section-title" style="margin-top:16px">🎮 游戏配置</div>
        <div class="editor-grid"><div class="form-group"><label>对话历史保留条数</label><input id="set-ctx" type="number" min="10" max="500" value="${cfg.game?.max_context_messages||80}"><small style="color:var(--text-dim);font-size:0.7rem">越多AI越记得剧情·建议80~200</small></div>
        <div class="form-group"><label>自动存档间隔(分钟)</label><input id="set-autosave" type="number" min="1" max="60" value="${cfg.game?.auto_save_interval||5}"></div></div>
        <button class="btn btn-primary" onclick="SettingsPanel.save()" style="margin-top:12px">💾 保存设置</button>
        <div class="tag tag-green" style="margin-top:8px;display:block;text-align:center">配置修改即时生效·V4:1M上下文/384K输出</div></div>`;
    }catch(e){p.innerHTML='<div class="card">无法加载配置</div>';}
  },
  async save() {
    const cfg={deepseek:{model:document.getElementById('set-model').value,max_tokens:parseInt(document.getElementById('set-tokens').value)||8192,temperature:parseFloat(document.getElementById('set-temp').value)||0.8},game:{max_context_messages:parseInt(document.getElementById('set-ctx').value)||80,auto_save_interval:parseInt(document.getElementById('set-autosave').value)||5}};
    await API.admin.updateConfig(cfg); State.toast('设置已保存');
  },
};
