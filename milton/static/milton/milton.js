import{r as m,I as b,d as w}from"./chunks/define-m8hdFyVz.js";const y=":host{display:block}:host([hidden]){display:none}.trigger{all:unset;box-sizing:border-box;display:block;width:100%;cursor:pointer}.trigger:focus-visible{outline:revert}.content{display:grid;grid-template-rows:0fr;visibility:hidden;transition:grid-template-rows var(--milton-collapsible-duration, .3s) var(--milton-collapsible-easing, ease),visibility 0s linear var(--milton-collapsible-duration, .3s)}:host([open]) .content{grid-template-rows:1fr;visibility:visible;transition-delay:0s}.inner{min-height:0;overflow:hidden}.inner.settled{overflow:visible}@media(prefers-reduced-motion:reduce){.content{transition:none}:host([open]) .inner{overflow:visible}}",E=`<button
  part="trigger"
  class="trigger"
  type="button"
  aria-expanded="\${open}"
  aria-controls="content"
  click.trigger="toggle()"
>
  <slot name="trigger"></slot>
</button>
<div
  part="content"
  id="content"
  class="content"
  inert.bind="!open"
  transitionend.trigger="onTransitionEnd($event)"
>
  <div class="inner \${settled ? 'settled' : ''}">
    <slot></slot>
  </div>
</div>
`,S=n=>n===!0||n===""||typeof n=="string"&&n!=="false";class ${static template=`<style>${y}</style>${E}`;static shadowOptions={mode:"open"};static bindables={open:{set:S},group:{}};open=!1;group="";settled=!1;host=m(b);binding(){this.matchesAddress()&&(this.open=!0),this.settled=this.open}attached(){this.host.toggleAttribute("open",this.open),window.addEventListener("hashchange",this.onHashChange)}detaching(){window.removeEventListener("hashchange",this.onHashChange)}openChanged(t){this.settled=!1,this.host.toggleAttribute("open",t),t&&this.closeOthersInGroup(),this.host.dispatchEvent(new CustomEvent("milton:toggle",{bubbles:!0,composed:!0,detail:{open:t}}))}toggle(){this.open=!this.open,this.updateAddress()}onTransitionEnd(t){t.propertyName==="grid-template-rows"&&(this.settled=this.open)}onHashChange=()=>{this.matchesAddress()&&(this.open=!0)};matchesAddress(){return this.host.id!==""&&window.location.hash===`#${this.host.id}`}updateAddress(){const t=this.host.id;if(!t)return;const e=new URL(window.location.href);if(this.open)e.hash=t;else if(e.hash===`#${t}`)e.hash="";else return;window.history.replaceState(window.history.state,"",e)}closeOthersInGroup(){if(!this.group)return;const t=`milton-collapsible[group="${CSS.escape(this.group)}"]`;for(const e of document.querySelectorAll(t))e!==this.host&&(e.open=!1)}}const A="modulepreload",C=function(n,t){return new URL(n,t).href},g={},k=function(t,e,h){let p=Promise.resolve();if(e&&e.length>0){let v=function(s){return Promise.all(s.map(l=>Promise.resolve(l).then(a=>({status:"fulfilled",value:a}),a=>({status:"rejected",reason:a}))))};const r=document.getElementsByTagName("link"),i=document.querySelector("meta[property=csp-nonce]"),f=i?.nonce||i?.getAttribute("nonce");p=v(e.map(s=>{if(s=C(s,h),s in g)return;g[s]=!0;const l=s.endsWith(".css"),a=l?'[rel="stylesheet"]':"";if(h)for(let c=r.length-1;c>=0;c--){const d=r[c];if(d.href===s&&(!l||d.rel==="stylesheet"))return}else if(document.querySelector(`link[href="${s}"]${a}`))return;const o=document.createElement("link");if(o.rel=l?"stylesheet":A,l||(o.as="script"),o.crossOrigin="",o.href=s,f&&o.setAttribute("nonce",f),document.head.appendChild(o),l)return new Promise((c,d)=>{o.addEventListener("load",c),o.addEventListener("error",()=>d(new Error(`Unable to preload CSS for ${s}`)))})}))}function u(r){const i=new Event("vite:preloadError",{cancelable:!0});if(i.payload=r,window.dispatchEvent(i),!i.defaultPrevented)throw r}return p.then(r=>{for(const i of r||[])i.status==="rejected"&&u(i.reason);return t().catch(u)})};class L{static template="";host=m(b);slider;connected=!1;attached(){this.connected=!0,this.start()}detaching(){this.connected=!1,this.slider?.destroy(),this.slider=void 0}async start(){const{createSlider:t}=await k(async()=>{const{createSlider:e}=await import("./chunks/swiper-DJPYXm0y.js");return{createSlider:e}},[],import.meta.url);this.connected&&!this.slider&&(this.slider=t(this.host,this.readOptions()))}readOptions(){const t=this.host.querySelector(':scope > script[type="application/json"]');try{return JSON.parse(t?.textContent||"{}")}catch{return{}}}}const O={"milton-collapsible":$,"milton-slider":L};w(O);
