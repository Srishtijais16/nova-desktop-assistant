import React, {useEffect, useRef, useState} from 'react';
import {Activity, ArrowRight, AudioLines, BookOpen, CalendarDays, Check, ChevronRight, CircuitBoard, Clock3, Command as CommandIcon, FileText, Layers3, Library, Mic, Radio, Search, Terminal, Volume2, X} from 'lucide-react';

const pages = [['Console', Terminal], ['Agenda', CalendarDays], ['Research library', Library], ['Activity', Activity]];
const examples = [
  {label:'Schedule a review', icon:CalendarDays, text:'Schedule a project review tomorrow at 3 PM'},
  {label:'Find the IEEE paper', icon:FileText, text:'Find the IEEE paper'},
  {label:'Prepare a briefing', icon:Layers3, text:'Brief me for tomorrow'}
];
const titles = {Console:'Command console', Agenda:'Workspace agenda', 'Research library':'Research library', Activity:'Run history'};
const dateLabel = day => new Date(day+'T12:00:00').toLocaleDateString(undefined,{month:'short',day:'numeric'});
const linkFor = id => '/api/library/'+encodeURIComponent(id);

async function api(path, options) {
  const res = await fetch('/api/'+path,options);
  if (!res.ok) {
    const error = await res.json().catch(()=>({}));
    throw new Error(typeof error.detail==='string'?error.detail:'Request failed ('+res.status+').');
  }
  return res.json();
}

function Wave({active}) {
  return <div aria-hidden="true" className={'wave '+(active?'active':'')}>{Array.from({length:96},(_,i)=>{
    const x=i/95;
    const shape=Math.exp(-Math.pow((x-.62)/.22,2))*62 + Math.exp(-Math.pow((x-.22)/.08,2))*28;
    return <i key={i} style={{height:(3+shape*(.15+Math.abs(Math.sin(i*.43)*Math.cos(i*.14))*.85))+'px',animationDelay:(i%8)*.06+'s'}}/>;
  })}</div>;
}

function EventList({events}) {
  return <div className="events">{events.map(e=><div key={e.id} className="event"><CalendarDays size={16}/><b>{e.title}</b><span>{dateLabel(e.day)} · {e.time}</span></div>)}</div>;
}
function Result({run,docs}) {
  const [speechError,setSpeechError]=useState('');
  const speak=()=>{
    if(!window.speechSynthesis) return setSpeechError('Speech playback is unavailable in this browser.');
    const voice=new SpeechSynthesisUtterance(run.answer);
    voice.onerror=()=>setSpeechError('Speech playback was interrupted.');
    window.speechSynthesis.cancel(); window.speechSynthesis.speak(voice);
  };
  return <article className="result"><header><span className="overline">Run result</span><button title="Read result aloud" aria-label="Read result aloud" onClick={speak}><Volume2 size={17}/></button></header>
    <h3>{run.command}</h3><p>{run.answer}</p>{speechError&&<small>{speechError}</small>}
    {!!run.events.length&&<EventList events={run.events}/>}
    {run.documents.map(id=><a className="filelink" key={id} href={linkFor(id)} target="_blank" rel="noreferrer"><FileText size={16}/>{docs.find(d=>d.id===id)?.title}<ArrowRight size={14}/></a>)}
    <div className="trace">{run.trace.map((step,i)=><div key={i}><Check size={14}/><b>{step.agent}</b><span>{step.detail}</span></div>)}</div></article>;
}
function Research({docs}) {
  const [query,setQuery]=useState('');
  const [kind,setKind]=useState('All');
  const found=docs.filter(d=>(kind==='All'||d.kind===kind)&&(d.title+' '+d.description).toLowerCase().includes(query.toLowerCase()));
  return <section className="panel"><div className="tools"><label><Search size={16}/><input placeholder="Search research files" aria-label="Search research files" value={query} onChange={e=>setQuery(e.target.value)}/></label>
    <select aria-label="Document type" value={kind} onChange={e=>setKind(e.target.value)}>{['All',...new Set(docs.map(d=>d.kind))].map(k=><option key={k}>{k}</option>)}</select></div>
    {found.map(d=><a key={d.id} className="doc" href={linkFor(d.id)} target="_blank" rel="noreferrer"><FileText/><div><small>{d.kind}</small><h3>{d.title}</h3><p>{d.description}</p></div><ArrowRight size={17}/></a>)}
    {!found.length&&<p>No matching files.</p>}</section>;
}

export default function App() {
  const [page,setPage]=useState('Console'),[state,setState]=useState(null),[input,setInput]=useState('');
  const [mode,setMode]=useState('local'),[error,setError]=useState(''),[busy,setBusy]=useState(false),[listening,setListening]=useState(false);
  const [selected,setSelected]=useState(null);
  const active=useRef(false), mic=useRef(null),pending=useRef(null),editor=useRef(null);
  async function refresh(){const data=await api('workspace');setState(data);return data;}
  useEffect(()=>{refresh().catch(e=>setError(e.message));return()=>mic.current?.abort();},[]);
  async function send(text) {
    const command=text.trim(); if(!command||active.current)return;
    active.current=true;setBusy(true);setError('');mic.current?.stop();
    if(pending.current?.command!==command||pending.current?.mode!==mode)
      pending.current={command,mode,request_id:crypto.randomUUID()};
    try {
      const run=await api('commands',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(pending.current)});
      setSelected(run);setInput('');pending.current=null;await refresh();
    } catch(e) {setError(e.message);}
    finally {active.current=false;setBusy(false);}
  }
  function dictate() {
    const Recognition=window.SpeechRecognition||window.webkitSpeechRecognition;
    if(!Recognition) return setError('Voice input is unavailable in this browser. Type a command or use a shortcut.');
    if(listening){mic.current?.stop();return;}
    const service=new Recognition();mic.current=service;service.lang='en-US';
    service.onstart=()=>setListening(true);service.onend=()=>setListening(false);
    service.onerror=e=>setError('Microphone: '+e.error+'. You can also type your command.');
    service.onresult=e=>{setInput(e.results[0][0].transcript);editor.current?.focus();};
    try{setError('');service.start();}catch{setError('Unable to start microphone.');}
  }
  const docs=state?.documents||[],runs=state?.runs||[],events=state?.events||[];
  const run=selected||runs[0];
  const upcoming=state?events.filter(e=>e.day>=state.today):[];
  const history=()=>runs.length?runs.map(r=><button className="history" key={r.id} onClick={()=>{setSelected(r);setPage('Console');}}><Clock3 size={17}/><div><b>{r.command}</b><small>{new Date(r.created).toLocaleString()} · {r.mode}</small></div><ChevronRight size={16}/></button>):<p className="empty">Run a command to see its history here.</p>;
  return <div className="shell"><aside><div className="brand"><div className="brandicon"><AudioLines/></div><div>NOVA<small>Desktop assistant</small></div></div>
    <div className="navtitle">Workspace</div><nav>{pages.map(([name,Icon])=><button key={name} aria-current={page===name?'page':undefined} onClick={()=>setPage(name)}><Icon size={18}/>{name}</button>)}</nav>
    <div className="asidefoot"><span className="dot"/>{state?'Workspace connected':'Connecting to workspace'}</div></aside>
    <main><div className="top"><span>Workspace <ChevronRight size={13}/> {page}</span><span><Radio size={15}/> Local desktop</span></div>
    <div className="content"><header className="pagehead"><div><div className="overline">NOVA / Workspace</div><h1>{titles[page]}</h1></div>
    {page==='Console'&&<label className="mode">Planner <select value={mode} disabled={busy} onChange={e=>setMode(e.target.value)}><option value="local">Local</option><option value="groq" disabled={!state?.groq}>Groq{state?.groq?'':' · unconfigured'}</option></select></label>}</header>
    {error&&<div role="alert" className="alert">{error}<button aria-label="Dismiss" onClick={()=>setError('')}><X size={16}/></button></div>}
    {!state&&<button onClick={()=>refresh().then(()=>setError('')).catch(e=>setError(e.message))}>Reconnect workspace</button>}
    {page==='Console'&&<><section className="commandbox"><div className="signal"><div><span className="signalstatus"><span className="dot"/>{busy?'Processing request':listening?'Listening':state?'Assistant ready':'Connecting'}</span><h2>What’s on your agenda?</h2></div><Wave active={busy||listening}/></div>
    <form onSubmit={e=>{e.preventDefault();send(input);}}><CommandIcon size={18}/><input ref={editor} aria-label="Command" placeholder="Ask NOVA to schedule, find or prepare…" maxLength={600} value={input} onChange={e=>setInput(e.target.value)}/>
    <button type="button" disabled={busy} className="mic" onClick={dictate} title={listening?'Stop dictation':'Dictate a command'} aria-label="Dictate a command"><Mic size={18}/></button>
    <button className="send" disabled={!input.trim()||busy||!state} aria-label="Run command"><ArrowRight size={20}/></button></form></section>
    <div className="shortcuts">{examples.map(({icon:Icon,label,text})=><button key={label} disabled={busy||!state} onClick={()=>send(text)}><Icon size={17}/>{label}<ArrowRight size={14}/></button>)}</div>
    <div className="columns"><div><h2>Command activity</h2>{run?<Result run={run} docs={docs}/>:<div className="emptycard"><Terminal size={30}/><h3>Your first run starts here</h3><p>Choose a shortcut or enter a command above. Its result and agent steps will appear here.</p></div>}</div>
    <div><h2>Workspace agents</h2><div className="panel agents">{[[CircuitBoard,'Coordinator',mode==='groq'?state?.model:'Local command planner'],[CalendarDays,'Calendar','Events and daily agenda'],[BookOpen,'Research','Manuscripts and certificates']].map(([Icon,name,detail])=><div key={name}><span className="iconTile"><Icon size={19}/></span><div><b>{name}</b><small>{detail}</small></div></div>)}</div>
    <button className="summary" onClick={()=>setPage('Agenda')}><CalendarDays/><div><b>{upcoming.length} upcoming {upcoming.length===1?'event':'events'}</b><small>Open workspace agenda</small></div><ChevronRight size={16}/></button></div></div></>}
    {page==='Agenda'&&<section className="panel"><h2>Scheduled events</h2>{events.length?<EventList events={events}/>:<p className="empty">Your calendar is clear. Schedule a review from the console.</p>}</section>}
    {page==='Research library'&&<Research docs={docs}/>}
    {page==='Activity'&&<section className="panel">{history()}</section>}
    </div></main></div>;
}
