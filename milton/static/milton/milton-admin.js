import{r as p,I as b,d as h}from"./chunks/define-m8hdFyVz.js";const m="data-milton-show-when",r="milton-admin-hidden";function f(o){try{const e=JSON.parse(o.getAttribute(m)??"");return typeof e.field=="string"&&Array.isArray(e.values)?e:void 0}catch{return}}function g(o,e){const t=o.elements.namedItem(e);return t instanceof HTMLInputElement&&t.type==="checkbox"?t.checked?t.value:"":t instanceof RadioNodeList||t instanceof HTMLInputElement||t instanceof HTMLSelectElement||t instanceof HTMLTextAreaElement?t.value:""}function v(o){const e=o.closest(".fieldBox");if(!e)return o.closest(".form-row");const t=e.parentElement;return t&&!t.matches(".form-row, .form-multiline")?t:e}const d=o=>o.closest(`.${r}`)!==null;function u(o=document){const e=new Set,t=new Set;for(const n of o.querySelectorAll(`[${m}]`)){const i=f(n),s=n.closest("form"),l=v(n);if(!i||!s||!l)continue;l.classList.toggle(r,!i.values.includes(g(s,i.field)));const a=n.closest(".form-row");a&&a!==l&&e.add(a);const c=n.closest("fieldset");c&&t.add(c)}for(const n of e){const i=[...n.querySelectorAll(".fieldBox")];n.classList.toggle(r,i.length>0&&i.every(d))}for(const n of t){n.classList.remove(r);const i=[...n.querySelectorAll(".form-row")];n.classList.toggle(r,i.length>0&&i.every(d))}}function k(){u(),document.addEventListener("change",()=>u())}const x=":host{display:block;flex:1 1 auto;width:100%;max-width:44rem}.empty{margin:0 0 .5rem;color:var(--milton-admin-text-quiet)}.rule{margin-bottom:.75rem;padding:.5rem .75rem .25rem;border:1px solid var(--milton-admin-border);border-radius:4px;background:var(--milton-admin-surface)}.screens,.line{display:flex;align-items:center;gap:.375rem;margin-bottom:.375rem}.screens{padding-bottom:.375rem;border-bottom:1px solid var(--milton-admin-border)}.duplicate{margin:0 0 .375rem;color:var(--milton-admin-error)}select,input{box-sizing:border-box;min-height:2rem;margin:0;padding:.25rem .375rem;border:1px solid var(--milton-admin-border);border-radius:4px;background:var(--milton-admin-background);color:var(--milton-admin-text);font:inherit}.breakpoint{flex:1 1 12rem;min-width:0}.applies-to{flex:0 0 8rem}.name{flex:1 1 12rem;min-width:8rem}.value{flex:1 1 12rem;min-width:7rem}.unit{flex:0 0 1.5rem;color:var(--milton-admin-text-quiet)}button{margin:0;padding:0;border:0;background:none;color:var(--milton-admin-link);font:inherit;cursor:pointer}.remove{flex:0 0 1.5rem;height:2rem;color:var(--milton-admin-text-quiet);font-size:1.25em;line-height:1}.remove-rule{flex:0 0 auto;margin-left:auto;color:var(--milton-admin-text-quiet)}.remove:hover,.remove:focus-visible,.remove-rule:hover,.remove-rule:focus-visible{color:var(--milton-admin-text)}.add{padding:.25rem 0}.add:hover{text-decoration:underline}.add-rule{font-weight:600}",y=`<p if.bind="!rules.length" class="empty">\${labels.empty}</p>
<div class="rule" repeat.for="rule of rules">
  <div class="screens">
    <select
      class="breakpoint"
      aria-label.bind="labels.breakpoint"
      change.trigger="setBreakpoint(rule, $event.target.value)"
    >
      <option
        repeat.for="breakpoint of breakpoints"
        value.bind="breakpoint.name"
        selected.bind="breakpoint.name === rule.breakpoint"
      >
        \${breakpoint.label}
      </option>
    </select>
    <select
      class="applies-to"
      aria-label.bind="labels.appliesTo"
      change.trigger="setAppliesTo(rule, $event.target.value)"
    >
      <option
        repeat.for="choice of appliesTo"
        value.bind="choice.value"
        selected.bind="choice.value === rule.appliesTo"
      >
        \${choice.label}
      </option>
    </select>
    <button class="remove-rule" type="button" click.trigger="removeRule(rule)">\${labels.removeRule}</button>
  </div>
  <p if.bind="rule.duplicate" class="duplicate">\${labels.duplicate}</p>
  <div class="line" repeat.for="line of rule.lines">
    <select class="name" aria-label.bind="labels.setting" change.trigger="rename(line, $event.target.value)">
      <option
        repeat.for="setting of line.available"
        value.bind="setting.name"
        selected.bind="setting.name === line.name"
      >
        \${setting.label}
      </option>
    </select>
    <input
      if.bind="line.setting.kind === 'number'"
      class="value"
      type="number"
      step="1"
      min.bind="line.setting.minimum"
      max.bind="line.setting.maximum ?? ''"
      aria-label.bind="labels.value"
      value.to-view="line.value"
      input.trigger="setValue(line, $event.target.value)"
    />
    <select
      else
      class="value"
      aria-label.bind="labels.value"
      change.trigger="choose(line, $event.target.selectedIndex)"
    >
      <option repeat.for="choice of line.choices" selected.bind="choice.value === line.value">\${choice.label}</option>
    </select>
    <span class="unit">\${line.setting.unit}</span>
    <button
      class="remove"
      type="button"
      title.bind="labels.removeSetting"
      aria-label.bind="labels.removeSetting"
      click.trigger="removeLine(rule, line)"
    >
      &times;
    </button>
  </div>
  <button if.bind="rule.canAdd" class="add" type="button" click.trigger="addLine(rule)">+ \${labels.addSetting}</button>
</div>
<button class="add add-rule" type="button" click.trigger="addRule()">+ \${labels.addRule}</button>
`;class w{static template=`<style>${x}</style>${y}`;static shadowOptions={mode:"open"};rules=[];breakpoints=[];appliesTo=[];labels={breakpoint:"",appliesTo:"",setting:"",value:"",addRule:"",removeRule:"",addSetting:"",removeSetting:"",duplicate:"",empty:"",yes:"",no:""};host=p(b);settings=[];binding(){const e=this.readJson("script");this.breakpoints=e?.breakpoints??[],this.appliesTo=(e?.appliesTo??[]).map(([i,s])=>({value:i,label:s})),this.settings=e?.settings??[],this.labels={...this.labels,...e?.labels};const t=this.readJson("textarea"),n=new Set(this.breakpoints.map(i=>i.name));this.rules=(Array.isArray(t)?t:[]).filter(i=>i&&n.has(i.breakpoint)&&typeof i.settings=="object").map(i=>({breakpoint:i.breakpoint,appliesTo:i.applies_to||"lower",lines:Object.entries(i.settings??{}).map(([s,l])=>[this.settings.find(a=>a.name===s),l]).filter(s=>s[0]!==void 0).map(([s,l])=>this.makeLine(s,l)),canAdd:!1,duplicate:!1})),this.refresh()}addRule(){const e=new Set(this.rules.map(s=>`${s.breakpoint} ${s.appliesTo}`));let t=this.breakpoints[0]?.name??"",n=String(this.appliesTo[0]?.value??"lower");e:for(const s of this.appliesTo)for(const l of this.breakpoints)if(!e.has(`${l.name} ${s.value}`)){t=l.name,n=String(s.value);break e}const i={breakpoint:t,appliesTo:n,lines:[],canAdd:!1,duplicate:!1};this.settings[0]&&i.lines.push(this.makeLine(this.settings[0])),this.rules.push(i),this.changed()}removeRule(e){this.rules.splice(this.rules.indexOf(e),1),this.changed()}setBreakpoint(e,t){e.breakpoint=t,this.changed()}setAppliesTo(e,t){e.appliesTo=t,this.changed()}addLine(e){const t=this.unused(e)[0];t&&(e.lines.push(this.makeLine(t)),this.changed())}removeLine(e,t){e.lines.splice(e.lines.indexOf(t),1),this.changed()}rename(e,t){const n=this.settings.find(i=>i.name===t);n&&n!==e.setting&&(Object.assign(e,this.makeLine(n)),this.changed())}choose(e,t){const n=e.choices[t];n&&this.setValue(e,n.value)}setValue(e,t){e.value=t,this.write()}changed(){this.refresh(),this.write()}makeLine(e,t){const n=this.choicesOf(e);return{name:e.name,setting:e,choices:n,value:t??(e.kind==="number"?e.minimum:n[0]?.value??null),available:[]}}choicesOf(e){return e.kind==="boolean"?[{value:!0,label:this.labels.yes},{value:!1,label:this.labels.no}]:e.choices.map(([t,n])=>({value:t,label:n}))}unused(e){const t=new Set(e.lines.map(n=>n.name));return this.settings.filter(n=>!t.has(n.name))}refresh(){const e=new Map;for(const t of this.rules){const n=`${t.breakpoint} ${t.appliesTo}`;e.set(n,(e.get(n)??0)+1)}for(const t of this.rules){const n=this.unused(t);for(const i of t.lines)i.available=this.settings.filter(s=>s===i.setting||n.includes(s));t.canAdd=n.length>0,t.duplicate=(e.get(`${t.breakpoint} ${t.appliesTo}`)??0)>1}}write(){const e=this.host.querySelector(":scope > textarea");if(!e)return;const t=this.rules.map(n=>{const i={};for(const s of n.lines)i[s.name]=s.setting.kind==="number"?T(s.value):s.value;return{breakpoint:n.breakpoint,applies_to:n.appliesTo,settings:i}});e.value=JSON.stringify(t),e.dispatchEvent(new Event("change",{bubbles:!0}))}readJson(e){const t=this.host.querySelector(`:scope > ${e}`),n=t instanceof HTMLTextAreaElement?t.value:t?.textContent;try{const i=JSON.parse(n||"null");return i!==null&&typeof i=="object"?i:void 0}catch{return}}}function T(o){const e=typeof o=="number"?o:Number.parseInt(String(o??""),10);return Number.isFinite(e)?e:null}const $={"milton-responsive-rules":w};h($);k();
