import{r as h,I as f,d as b}from"./chunks/define-m8hdFyVz.js";const m="data-milton-show-when",o="milton-admin-hidden";function g(s){try{const e=JSON.parse(s.getAttribute(m)??"");return typeof e.field=="string"&&Array.isArray(e.values)?e:void 0}catch{return}}function v(s,e){const t=s.elements.namedItem(e);return t instanceof HTMLInputElement&&t.type==="checkbox"?t.checked?t.value:"":t instanceof RadioNodeList||t instanceof HTMLInputElement||t instanceof HTMLSelectElement||t instanceof HTMLTextAreaElement?t.value:""}function p(s){const e=s.closest(".fieldBox");if(!e)return s.closest(".form-row");const t=e.parentElement;return t&&!t.matches(".form-row, .form-multiline")?t:e}const d=s=>s.closest(`.${o}`)!==null;function u(s=document){const e=new Set,t=new Set;for(const n of s.querySelectorAll(`[${m}]`)){const i=g(n),l=n.closest("form"),a=p(n);if(!i||!l||!a)continue;a.classList.toggle(o,!i.values.includes(v(l,i.field)));const r=n.closest(".form-row");r&&r!==a&&e.add(r);const c=n.closest("fieldset");c&&t.add(c)}for(const n of e){const i=[...n.querySelectorAll(".fieldBox")];n.classList.toggle(o,i.length>0&&i.every(d))}for(const n of t){n.classList.remove(o);const i=[...n.querySelectorAll(".form-row")];n.classList.toggle(o,i.length>0&&i.every(d))}}function x(){u(),document.addEventListener("change",()=>u())}const y=":host{display:block;min-width:21rem}.line{display:flex;align-items:center;gap:.375rem;margin-bottom:.375rem}select,input{box-sizing:border-box;min-height:2rem;margin:0;padding:.25rem .375rem;border:1px solid var(--milton-admin-border);border-radius:4px;background:var(--milton-admin-background);color:var(--milton-admin-text);font:inherit}.name{flex:1 1 10rem;min-width:0}.value{flex:0 0 7rem;width:7rem}.unit{flex:0 0 1.5rem;color:var(--milton-admin-text-quiet)}button{margin:0;padding:0;border:0;background:none;color:var(--milton-admin-link);font:inherit;cursor:pointer}.remove{flex:0 0 1.5rem;height:2rem;color:var(--milton-admin-text-quiet);font-size:1.25em;line-height:1}.remove:hover,.remove:focus-visible{color:var(--milton-admin-text)}.add{padding:.25rem 0}.add:hover{text-decoration:underline}",w=`<div class="line" repeat.for="line of lines">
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
    title.bind="labels.remove"
    aria-label.bind="labels.remove"
    click.trigger="remove(line)"
  >
    &times;
  </button>
</div>
<button if.bind="canAdd" class="add" type="button" click.trigger="add()">+ \${labels.add}</button>
`;class k{static template=`<style>${y}</style>${w}`;static shadowOptions={mode:"open"};lines=[];labels={setting:"",value:"",add:"",remove:"",yes:"",no:""};canAdd=!1;host=h(f);settings=[];binding(){const e=this.readJson("script");this.settings=e?.settings??[],this.labels={...this.labels,...e?.labels};const t=this.readJson("textarea")??{};this.lines=Object.entries(t).map(([n,i])=>[this.settings.find(l=>l.name===n),i]).filter(n=>n[0]!==void 0).map(([n,i])=>this.makeLine(n,i)),this.refresh()}add(){const e=this.unused()[0];e&&(this.lines.push(this.makeLine(e)),this.changed())}remove(e){this.lines.splice(this.lines.indexOf(e),1),this.changed()}rename(e,t){const n=this.settings.find(i=>i.name===t);n&&n!==e.setting&&(Object.assign(e,this.makeLine(n)),this.changed())}choose(e,t){const n=e.choices[t];n&&this.setValue(e,n.value)}setValue(e,t){e.value=t,this.write()}changed(){this.refresh(),this.write()}makeLine(e,t){const n=this.choicesOf(e);return{name:e.name,setting:e,choices:n,value:t??(e.kind==="number"?e.minimum:n[0]?.value??null),available:[]}}choicesOf(e){return e.kind==="boolean"?[{value:!0,label:this.labels.yes},{value:!1,label:this.labels.no}]:e.choices.map(([t,n])=>({value:t,label:n}))}unused(){const e=new Set(this.lines.map(t=>t.name));return this.settings.filter(t=>!e.has(t.name))}refresh(){const e=this.unused();for(const t of this.lines)t.available=this.settings.filter(n=>n===t.setting||e.includes(n));this.canAdd=e.length>0}write(){const e=this.host.querySelector(":scope > textarea");if(!e)return;const t={};for(const n of this.lines)t[n.name]=n.setting.kind==="number"?L(n.value):n.value;e.value=JSON.stringify(t),e.dispatchEvent(new Event("change",{bubbles:!0}))}readJson(e){const t=this.host.querySelector(`:scope > ${e}`),n=t instanceof HTMLTextAreaElement?t.value:t?.textContent;try{const i=JSON.parse(n||"null");return i!==null&&typeof i=="object"?i:void 0}catch{return}}}function L(s){const e=typeof s=="number"?s:Number.parseInt(String(s??""),10);return Number.isFinite(e)?e:null}const S={"milton-rule-settings":k};b(S);x();
