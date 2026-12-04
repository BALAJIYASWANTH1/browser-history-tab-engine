"use strict";
function newState(){return{tabs:[{name:"Tab 1",back:[],current:"Home",forward:[]}],active:0,tabNo:1,log:[],seq:0};}
let state=newState();
let lastProblems=[];
const $=id=>document.getElementById(id);
const tab=()=>state.tabs[state.active];
const total=t=>t.back.length+1+t.forward.length;
function esc(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"}[c]));}

/* ---------- consistency check: returns a list of problems (empty = consistent) ---------- */
function validate(){
 const d=[];
  if(state.tabs.length===0){
  if(state.active!==-1)d.push("Active tab index must be -1 when no tabs exist");
 }else if(!Number.isInteger(state.active)||state.active<0||state.active>=state.tabs.length){
  d.push("Active tab index is invalid");
 };
 const names=new Set();
 state.tabs.forEach(t=>{
  if(names.has(t.name))d.push(t.name+": duplicate tab name");
  names.add(t.name);
  if(!Array.isArray(t.back)||!Array.isArray(t.forward)){d.push(t.name+": history is not a list");return;}
  if(typeof t.current!=="string"||!t.current)d.push(t.name+": missing current page");
  [...t.back,...t.forward].forEach(p=>{if(typeof p!=="string"||!p)d.push(t.name+": invalid entry in history");});
 });
 return d;
}

/* ---------- logging and feedback ---------- */
function addLog(action,ok,pass){
 state.seq++;
 const t=state.tabs[state.active];
 state.log.push({n:state.seq,action,ok,pass,tab:t?t.name:"?",time:new Date().toLocaleTimeString()});
}
function showMsg(text,kind){const m=$("msg");m.textContent=text||"";m.className="msg"+(kind?" "+kind:"");}
// A successful action: run the structural check plus action-specific assertions, then log it
function finish(label,okMsg,extra){
 const problems=validate().concat(extra||[]);
 lastProblems=problems;
 addLog(label,true,problems.length===0);
 showMsg(problems.length?"Inconsistency detected after "+label:okMsg,problems.length?"err":"ok");
 render();
}
// A rejected action: state is unchanged, explain why next to the controls and in the log
function fail(label,reason){
 addLog(label+" - "+reason,false,true);
 showMsg(reason,"err");
 render();
 return false;
}

/* ---------- rendering ---------- */
function render(){
 const empty=state.tabs.length===0;
 const t=empty?null:tab();

 $("address").textContent=empty?"No tabs open":t.current;
 $("current").textContent=empty?"No tabs open":t.current;
 $("count").textContent=state.tabs.length+" tab"+(state.tabs.length===1?"":"s");

 $("tabs").innerHTML=state.tabs.map((x,i)=>`
  <div class="tab-wrap ${i===state.active?"active":""}">
   <button class="tab" onclick="switchTab(${i})">
    ${esc(x.name)}<br>
    <span class="muted">${esc(x.current)}</span>
   </button>
   <button class="tab-close" onclick="closeTab(${i})" title="Close ${esc(x.name)}" aria-label="Close ${esc(x.name)}">×</button>
  </div>
 `).join("");

 if(empty){
  drawHistory("backList",[]);
  drawHistory("forwardList",[]);
 }else{
  drawHistory("backList",t.back);
  drawHistory("forwardList",[...t.forward].reverse());
 }

 $("back").disabled=empty||!t.back.length;
 $("forward").disabled=empty||!t.forward.length;
 $("close").disabled=empty;
 $("visit").disabled=empty;
 $("page").disabled=empty;
 $("prev").disabled=state.tabs.length<2;
 $("next").disabled=state.tabs.length<2;

 const ok=lastProblems.length===0;
 $("badge").textContent=ok?"CONSISTENT":"CHECK FAILED";
 $("badge").style.background=ok?"#34d3991f":"#f871711f";
 $("badge").style.color=ok?"#34d399":"#f87171";
 $("badge").style.borderColor=ok?"#34d39955":"#f8717155";
 $("check").textContent=ok?"\u2713 State is consistent":"\u2715 Inconsistency detected";
 $("check").className="check"+(ok?"":" bad");
 $("details").innerHTML=ok?"<li>All tabs and history lists are valid. Rules verified after every action.</li>":lastProblems.map(x=>"<li>"+esc(x)+"</li>").join("");
 $("log").innerHTML=[...state.log].reverse().map(x=>
  `<li value="${x.n}" class="${x.ok?(x.pass?"":"fail"):"err"}"><b>${esc(x.action)}</b>${x.ok?`<span class="tag ${x.pass?"pass":"bad"}">${x.pass?"check passed":"CHECK FAILED"}</span>`:""}<br><span class="time">${esc(x.time)} \u2022 ${esc(x.tab)}</span></li>`).join("");
}
function drawHistory(id,items){
 const box=$(id);box.className="box"+(items.length?"":" empty");
 box.innerHTML=items.length?items.map(x=>`<div class="item">${esc(x)}</div>`).join(""):"Empty";
}

/* ---------- actions ---------- */
function visit(raw){
 const p=String(raw).trim();
 if(!state.tabs.length)return fail("VISIT","no tabs are open");
 if(!p)return fail("VISIT","page name cannot be empty");
 if(p.length>20)return fail("VISIT","page name is too long (max 20 characters)");
 const t=tab();
 if(p===t.current)return fail('VISIT "'+p+'"',"you are already on this page");
 const oldBack=t.back.length,old=t.current;
 t.back.push(t.current);
 t.current=p;
 t.forward=[]; // key rule: a new visit replaces the old forward history
 const extra=[];
 if(t.forward.length)extra.push("Forward history was not cleared after a visit");
 if(t.current!==p||t.back.length!==oldBack+1||t.back[t.back.length-1]!==old)extra.push("Visit did not update history correctly");
 finish('VISIT "'+p+'"','Visited "'+p+'".',extra);
 return true;
}
function back(){
 if(!state.tabs.length)return fail("BACK","no tabs are open");
 const t=tab();
 if(!t.back.length)return fail("BACK","there is no earlier page in this tab");
 const before=total(t),old=t.current;
 t.forward.push(t.current);
 t.current=t.back.pop();
 const extra=[];
 if(total(t)!==before)extra.push("Back changed the number of pages in the tab");
 if(t.forward[t.forward.length-1]!==old)extra.push("Back did not save the page in forward history");
 finish("BACK","Went back to \""+t.current+"\".",extra);
 return true;
}
function forward(){
  if(!state.tabs.length)return fail("FORWARD","no tabs are open");
 const t=tab();
 if(!t.forward.length)return fail("FORWARD","there is no forward history");
 const before=total(t),old=t.current;
 t.back.push(t.current);
 t.current=t.forward.pop();
 const extra=[];
 if(total(t)!==before)extra.push("Forward changed the number of pages in the tab");
 if(t.back[t.back.length-1]!==old)extra.push("Forward did not save the page in back history");
 finish("FORWARD","Went forward to \""+t.current+"\".",extra);
 return true;
}
function newTab(){
 const before=state.tabs.length;
 state.tabNo++;
 state.tabs.push({name:"Tab "+state.tabNo,back:[],current:"Home",forward:[]});
 state.active=state.tabs.length-1;
 const extra=[];
 if(state.tabs.length!==before+1)extra.push("Tab count did not increase by one");
 finish("NEW TAB \u2192 "+tab().name,"Opened "+tab().name+".",extra);
 return true;
}
function switchTab(i){
 if(!Number.isInteger(i)||i<0||i>=state.tabs.length)return fail("SWITCH TAB","no such tab");
 state.active=i;
 const extra=state.active!==i?["Active tab was not updated"]:[];
 finish("SWITCH TAB \u2192 "+tab().name,"Switched to "+tab().name+".",extra);
 return true;
}
function cycle(d){
 if(state.tabs.length<2)return fail("CYCLE TAB","at least two tabs are required");
 return switchTab((state.active+d+state.tabs.length)%state.tabs.length);
}
function closeTab(index=state.active){
 if(!state.tabs.length)return fail("CLOSE TAB","no tabs are open");

 if(!Number.isInteger(index)||index<0||index>=state.tabs.length){
  return fail("CLOSE TAB","no such tab");
 }

 const oldActive=state.active;
 const name=state.tabs[index].name;
 const before=state.tabs.length;

 state.tabs.splice(index,1);

 if(state.tabs.length===0){
  state.active=-1;
 }else if(index<oldActive){
  state.active=oldActive-1;
 }else if(index===oldActive){
  state.active=Math.min(index,state.tabs.length-1);
 }

 const extra=state.tabs.length!==before-1?["Tab count did not decrease by one"]:[];
 finish("CLOSE TAB → "+name,"Closed "+name+".",extra);
 return true;
}

/* ---------- self-test: runs the rules on a throwaway state, then restores yours ---------- */
function selfTest(){
 const saved=state,savedProblems=lastProblems,savedMsg=$("msg").textContent;
 state=newState();lastProblems=[];
 const r=[],t=(name,cond)=>r.push({name,ok:!!cond});
 visit("a");visit("b");visit("c");back();back();
 t("Back twice returns to the first visited page",tab().current==="a");
 visit("d");
 t("Visiting after going back clears forward history",tab().forward.length===0&&tab().back.join()==="Home,a");
 t("Forward is rejected when forward history is empty",forward()===false&&tab().current==="d");
 newTab();
 t("New tab starts on Home with empty history",tab().current==="Home"&&!tab().back.length&&!tab().forward.length);
 visit("e");switchTab(0);
 t("Tabs keep independent histories",tab().current==="d"&&tab().back.join()==="Home,a");
 cycle(1);cycle(1);
 t("Next tab wraps around to the first tab",state.active===0);
 cycle(-1);
 t("Previous tab wraps around to the last tab",state.active===1);
 t("Invalid tab switch is rejected",switchTab(9)===false);
 t("Empty page name is rejected",visit("   ")===false);
 t("Page names longer than 20 characters are rejected",visit("123456789012345678901")===false);
 t("Page names of exactly 20 characters are accepted",visit("12345678901234567890")===true);
 t("Back on a first page is rejected",(newTab(),back())===false);
closeTab();closeTab();
t("Closing tabs leaves one tab",state.tabs.length===1);
t("Closing final tab is allowed",closeTab()===true&&state.tabs.length===0&&state.active===-1);
t("New tab works after all tabs are closed",(newTab(),state.tabs.length===1&&state.active===0));
 t("Every action passed its consistency check",state.log.every(x=>x.pass));
 state.tabs[0].current="";
 t("Check detects a corrupted state",validate().length>0);
 state=saved;lastProblems=savedProblems;
 render();showMsg(savedMsg,savedMsg?($("msg").className.includes("err")?"err":"ok"):"");
 const passed=r.filter(x=>x.ok).length;
 $("testsum").textContent=passed+" of "+r.length+" tests passed";
 $("testout").innerHTML=r.map(x=>`<li class="${x.ok?"ok":"no"}">${x.ok?"\u2713":"\u2715"} ${esc(x.name)}</li>`).join("");
 return r;
}

$("visit").onclick=()=>{if(visit($("page").value))$("page").value="";};
$("back").onclick=back;$("forward").onclick=forward;$("newtab").onclick=newTab;
$("prev").onclick=()=>cycle(-1);$("next").onclick=()=>cycle(1);$("close").onclick=closeTab;
$("selftest").onclick=selfTest;
$("page").addEventListener("keydown",e=>{if(e.key==="Enter")$("visit").onclick();});
window.switchTab=switchTab;
window.closeTab=closeTab;
render();
