// Листы героев внизу документа создают общие функции и состояние до запуска книги.
document.addEventListener("DOMContentLoaded", () => {
  const byId = id => document.getElementById(id);
  const { scenes, maps, originals, limit, guests, sleigh } = JSON.parse(byId("bookData").textContent);
  const icons = {
    expand:'<path d="M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6"/>',
    collapse:'<path d="M9 3v6H3m18 0h-6V3m0 18v-6h6M3 15h6v6"/>',
    search:'<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6M7 10h6m-3-3v6"/>',
    rose:'<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="7" stroke-dasharray=".3 2.45"/><path d="M12 1l2 8 9 3-9 2-2 9-2-9-9-2 9-3zM5 5l4 4m6 6 4 4M5 19l4-4m6-6 4-4"/><path fill="currentColor" d="m12 2 1.7 7L12 12l-2-3zM2 12l7-1.7L12 12l-3 2z"/>',
    snow:'<path d="M12 1v22m-9.5-16.5 19 11m-19 0 19-11M9 3l3 3 3-3M9 21l3-3 3 3M2 10l4.5-1.2L5 4M19 20l-1.5-4.8L22 14M5 20l1.5-4.8L2 14M22 10l-4.5-1.2L19 4"/>',
    shield:'<path d="M12 2 3 5v6c0 5 4 9 9 11 5-2 9-6 9-11V5zM12 7v9M8 11h8"/>',
    masks:'<path d="M2 6q5 2 10 0v6q0 6-5 8-5-2-5-8zM5 10l1 1m3 0 1-1m-5 5q2 2 4 0M10 4q5 1 11-2l1 6q.7 6-4 9l-3-1.5M15 8h1m2-1 1-1m-4 7q1-2 4-1"/>',
    home:'<path d="m2 11 10-9 10 9M5 9v12h5v-7h4v7h5V9M16 5V3h3v5"/>',
    book:'<path d="M12 6Q8 3 2 4v15q6-1 10 2 4-3 10-2V4q-6-1-10 2v15"/>',
    party:'<circle cx="9" cy="8" r="4"/><path d="M2 21v-2a6 6 0 0 1 6-6h2a6 6 0 0 1 6 6v2M16 4a4 4 0 0 1 0 8m2 2q4 1 4 7"/>',
    map:'<path d="m2 5 6-3 8 3 6-3v17l-6 3-8-3-6 3zM8 2v17m8-14v17"/>',
    scroll:'<path d="M6 16V5a3 3 0 1 1 6 0v2h10V5a3 3 0 0 0-3-3H9m10 5v12a3 3 0 1 1-6 0v-2H2v2a3 3 0 0 0 3 3h11M9 10h6m-6 3h4"/>',
    feather:'<path d="m2 22 15-15M5 19l1-8 8-8a5 5 0 0 1 7 7l-4 4h-5l2.5 2.5L13 18z"/>',
    crown:'<path d="m2 6 5 4 5-7 5 7 5-4-3 11H5zM6 21h12"/>',
    clock:'<circle cx="12" cy="12" r="9.5"/><path d="M12 6v6l4 2"/>',
    play:'<path d="M6 4v16l13-8z" fill="currentColor"/>',
    pause:'<path d="M7 4h3v16H7zM14 4h3v16h-3z" fill="currentColor"/>',
    list:'<rect x="5" y="4" width="14" height="18" rx="2"/><rect x="9" y="2" width="6" height="4" rx="1"/><path d="m8 13 3 3 5-6"/>',
    arrow:'<path d="M3 12h18m-7-7 7 7-7 7"/>',
    back:'<path d="M21 12H3m7-7-7 7 7 7"/>',
    coin:'<circle cx="8" cy="8" r="6"/><path d="M8 6v4m9-1a6 6 0 1 1-8 8m7-4v4"/>',
    settings:'<path d="M2 6h6m4 0h10M2 18h10m4 0h6M2 12h2m4 0h14"/><circle cx="10" cy="6" r="2"/><circle cx="14" cy="18" r="2"/><circle cx="6" cy="12" r="2"/>',
    pin:'<path d="M12 22Q4 14 4 10a8 8 0 0 1 16 0q0 4-8 12Z"/><circle cx="12" cy="10" r="3"/>',
    x:'<path d="m6 6 12 12M6 18 18 6"/>',
    letter:'<rect x="2" y="5" width="20" height="14" rx="2"/><path d="m3 6 9 7 9-7"/>',
    print:'<path d="M6 9V3h12v6M6 17H2V9h20v8h-4M6 14h12v7H6zM17 12h1"/>',
    download:'<path d="M12 2v14m-6-6 6 6 6-6M3 16v5h18v-5"/>',
    d4:'<path d="M12 2 1 19l12 3 10-3L12 2l1 20"/>',
    d6:'<path d="m12 1 10 5v12l-10 5-10-5V6zm0 22V11L2 6m10 5 10-5"/>',
    d8:'<path d="M12 1 2 12l10 11 10-11zM2 12l10 3 10-3M12 1v14"/>',
    d10:'<path d="M12 1 1 10l1 6 10 7 10-7 1-6zm0 0L6 13l6 4 6-4zM1 10l5 3m12 0 5-3m-11 7v6"/>',
    d12:'<path d="M12 1 3 5 1 15l5 6 10 2 7-8-2-10zM12 6l-6 5 2 6h8l2-6zM12 1v5M6 11 3 5m18 0-3 6M6 21l2-4m8 6v-6"/>',
    d20:'<path d="M12 1 2 6v12l10 5 10-5V6zM2 6l10 2 10-2M2 18l10-10 10 10H2zm0-12 5 12 5 5 5-5 5-12M12 1v7"/>'
  };
  const icon = id => `<svg class="bi" viewBox="0 0 24 24" aria-hidden="true" stroke="currentColor" fill="none" stroke-linecap="round" stroke-linejoin="round">${icons[id==='die'?'d20':id]}</svg>`;
  document.querySelectorAll("[data-i]").forEach(el => el.outerHTML = icon(el.dataset.i));
  document.querySelectorAll('.cover,.hook').forEach(el =>
    el.insertAdjacentHTML('beforeend',CORNER_SVG.replace('<svg ', '<svg class="filigree" ').repeat(4)));

  const book = byId('book'), popup = byId('popup'), body = byId('popBody');
  const storage = 'pchk_guests_v2_session';
  const fresh = () => ({ scene:0, started:false, coins:0, notes:"", edition:2, flags:[], size:6, extra:'',
    elapsed:0, tick:0, injuries:{}, round:1, sceneUses:{}, spoken:{}, rolls:[],
    departure:maps.departure, onFoot:false, onBayun:false, venue:'', origin:'fair', condition:{} });
  const previous = safeStorageGet(storage);
  let session = Object.assign(fresh(), previous);
  // Раньше в котле на старте лежало три монеты.
  if(previous && !previous.started && previous.coins===3) session.coins=0;
  // Прежние партии хранили выход с причала после полуночи. Остальные правки сохраняем.
  const routeEnd=maps.timeline.at(-1).minute;
  if(!Number.isInteger(session.departure)||session.departure<maps.departure||session.departure>routeEnd)
    session.departure=maps.departure;
  // Кого добавить к Арчи, Батыру и Тратате. Минимакс приходит вместе с Максиминусом.
  // За него играет Мастер, поэтому в число игроков он не входит.
  const lineups={3:[''],4:['sashasana','bayun','maximinus'],5:['sashasana+bayun','sashasana+maximinus','bayun+maximinus'],6:['sashasana+bayun+maximinus']};
  const sizes=Object.keys(lineups).map(Number), core=['archie','batyr','tratata'];
  const partyLabel=n=>n+' '+(n<5?'игрока':'игроков');
  // Раньше «не догнали» было отдельным вариантом, теперь героев в обоих случаях встречает Проша.
  if(session.chase==='tavern') session.chase='stayed';
  if(!sizes.includes(session.size)) session.size=6;
  if(!lineups[session.size].includes(session.extra)) session.extra=lineups[session.size][0];
  // В новой версии после ярмарки идут погоня, план и встреча с бандой.
  if(previous && previous.edition!==2){
    const remap=[0,1,2,2,3,4,4];
    session.scene=remap[previous.scene]??0;
    for(const key of ['sceneUses','spoken']){
      const old=session[key];
      session[key]=Object.fromEntries([0,1,4,5].map(i=>[remap[i],old[i]]));
    }
    session.flags=[];
    if(!maps.stops.some(s=>s.pin===session.venue)) session.venue='';
    if(previous.poster||previous.letter)
      session.notes=[session.notes,previous.poster,previous.letter].filter(Boolean).join('\n');
    delete session.poster;
    delete session.letter;
    delete session.dispatch;
  }
  let memoryOnly = false;
  function save() {
    if (!safeStorageSet(storage, session) && !memoryOnly) {
      memoryOnly=true;
      showSysToast('Браузер запретил сохранение. До закрытия вкладки игра продолжится в памяти.');
    }
  }
  const chapters = ['Новогодняя ярмарка','Погоня и подготовка','Праздник к нам приходит'];
  const roman = ['I','II','III'];
  const fmt = n => String(n).padStart(2,'0');
  const text = s => esc(s).replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>');
  const link = (label, attr, cls="textlink", i="arrow") => `<button class="${cls}" ${attr}>${label} ${icon(i)}</button>`;
  const prosha = ['Проша','Хозяин «Мокрого Якоря»','Пёс-зверолюд. Принял трактир у отца. Тот сам обслуживал настоящих Гостей и много рассказывал о них сыну. Проша помнит, где они сидели и куда ставили мешок. Что заказывали — понятия не имеет.'];
  const face = name => name===prosha[0]?`<span class="face" role="img" aria-label="${name}"></span>`:'';
  // По id, чтобы порядок карточек можно было менять.
  const roles = {archie:'Рэпер-бистмастер',batyr:'Богатырь-рыбак',tratata:'Мастерица бисера и мелких пакостей',sashasana:'Боевой гид-йог',bayun:'Кот-баюн',maximinus:'Маг-рунолог',minimax:'Говорящая шкатулка'};
  function home() {
    byId('partySize').textContent=partyLabel(session.size);
    byId('begin').querySelector('span').textContent=session.won?'Показать победу':session.started?'Продолжить игру':'Начать игру';
    byId('roster').innerHTML=characters.map((h,i)=>`<button class="pc" data-hero-sheet="${i}" title="${esc(h.name+' · '+h.archetype)}">
      <span class="pc-portrait">${portraitWithCrest(h)}</span>
      <span><strong>${esc(h.player||h.name||'Герой '+(i+1))}</strong><small>${esc(h.archetype===originals[i]?.archetype ? roles[h.id] : shortArchetype(h))}</small></span></button>`).join('');
    byId('acts').innerHTML=chapters.map((title,i)=>{
      const part=scenes.filter(s=>s.act===i+1);
      const first=scenes.indexOf(part[0]);
      return `<button class="act" data-scene="${first}"><div class="cap">Акт ${roman[i]} · ${part.reduce((n,s)=>n+s.minutes,0)} мин</div><h3>${title}</h3><small>${part.length===1?'Сцена '+(first+1):'Сцены '+(first+1)+'–'+(first+part.length)} &nbsp; ${icon('arrow')}</small></button>`;
    }).join('');
  }

  // Один таймер и один котёл на все разделы.
  const elapsed=()=>session.elapsed+(session.tick?Math.max(0,Date.now()-session.tick):0);
  const planEnd = scenes.map((_,i)=>scenes.slice(0,i+1).reduce((sum,s)=>sum+s.minutes,0));
  const planned = planEnd.at(-1);
  const reserve = limit - planned;
  function paceHint() {
    const el=book.querySelector('#scene [data-pace]');
    if(!el) return;
    const minute=Math.floor(elapsed()/60000);
    const n=session.scene;
    const late=minute-planEnd[n];
    let hint='';
    if(session.won) hint='Игра пройдена.';
    else if(minute>=limit) hint='Два часа истекли. Завершите текущий ход и объявите исход.';
    else if(n<scenes.length-1 && minute>=limit-scenes.at(-1).minutes)
      hint='Пора встречать Гостей. Используйте то, что герои уже подготовили.';
    else if(late>=0) hint='Пора завершать сцену. В запасе '+Math.max(0,reserve-late)+' мин.';
    else if(late>=-2) hint='До конца сцены по плану '+(-late)+' мин.';
    el.hidden=!hint;
    if(el.textContent!==hint) el.textContent=hint;
  }
  function clock() {
    let t=Math.floor(elapsed()/1000);
    const value=[Math.floor(t/3600),Math.floor(t/60)%60,t%60].map(fmt).join(':');
    book.querySelectorAll('[data-time]').forEach(el=>el.textContent=value);
    paceHint();
  }
  function running(run) {
    if (run && session.tick) return;
    session.elapsed=elapsed();
    session.tick=run?Date.now():0;
    if(run){session.started=true; session.won=false}
    if(page==='home') home();
    updateDesk();
  }
  function stepper(target,title) {
    return `<div class="counter"><button data-count="${target}" data-delta="-1" aria-label="Убавить · ${title}">−</button><b data-number="${target}"></b><button data-count="${target}" data-delta="1" aria-label="Добавить · ${title}">+</button></div>`;
  }
  const contacts=scenes.filter(s=>s.npc);
  const contactAt=scenes.findIndex(s=>s.npc?.id==='ilia');
  const contactViewer=byId('contactViewer');
  contactViewer.onclick=()=>contactViewer.close();
  contactViewer.onclose=()=>contactViewer.querySelector('img,.face')?.remove();
  function contactImage({title,npc}){
    if(!npc.portrait) return '';
    return `<button type="button" class="contact-art" data-contact-art aria-haspopup="dialog" aria-label="Показать портрет · ${esc(title)}" title="Показать портрет">
      <img src="${npc.portrait}" alt="${esc(title)}">${icon('search')}</button>`;
  }
  function contactHead({title,npc},heading){
    return `<div class="row contact-head"><${heading}>${esc(title)}</${heading}>
      <div class="contact-hp"><span>ХП</span>${stepper(npc.id,esc(title)+' · ХП')}</div></div>`;
  }
  function contactAbility({npc},open=false){
    const a=npc.ability;
    if(!a) return '';
    return `<details class="contact-power" ${open?'open':''}>
      <summary>${esc(a.name)} <span>Раз за бой</span></summary>
      <p>${esc(a.effect)}</p>
    </details>`;
  }
  function updateContacts(){
    for(const {npc} of contacts){
      const hp=Math.max(0,npc.hp-(session.injuries[npc.id]||0));
      book.querySelectorAll(`[data-number="${npc.id}"]`).forEach(counter=>{
        counter.textContent=hp+'/'+npc.hp;
        counter.previousElementSibling.disabled=hp===0;
        counter.nextElementSibling.disabled=hp===npc.hp;
      });
    }
  }
  const toolMarkup = `<div class="track">${icon('coin')}<span>Общий котёл</span>${stepper('coins','монеты')}</div>
    <div class="track">${icon('clock')}<span>За столом</span><div class="counter"><b data-time></b><button data-clock></button></div></div>
    <div class="dice">${[4,6,8,10,12,20].map(n=>`<button class="die" data-dice="${n}" title="Бросить d${n}">${icon('d'+n)}d${n}</button>`).join('')}</div>
    <div aria-live="polite" class="dice-log"></div>`;
  byId('desk').innerHTML=`<h3>Игровой стол<button class="quiet" data-modal="session" aria-label="Управление партией">${icon('settings')}</button></h3>`+toolMarkup;
  byId('mini').innerHTML=toolMarkup;
  function updateDesk(){
    clock();
    book.querySelectorAll('[data-number=coins]').forEach(el=>el.textContent=session.coins);
    book.querySelectorAll('[data-count=coins][data-delta="-1"]').forEach(el=>el.disabled=session.coins<=0);
    book.querySelectorAll('[data-clock]').forEach(el=>{
      el.innerHTML=icon(session.tick?'pause':'play');
      el.title=session.tick?'Остановить таймер':'Запустить таймер';
      el.setAttribute('aria-label',el.title);
    });
    book.querySelectorAll('.dice-log').forEach(log=>{
      log.innerHTML=session.rolls.slice(0,popup.contains(log)?6:1).map(([n,v])=>
        `<div><span>d${n} ${n===20?(v===20?'· Критический успех':v===1?'· Критический провал':''):''}</span><b>${v}</b></div>`).join('');
    });
    save();
  }
  const bonusText = ()=>`В котле ${session.coins}. К чаю полагается ${session.coins>=5?'три свёртка':session.coins>=3?'два свёртка':session.coins?'один свёрток':'пирог от Проши'} на всех.`;
  setInterval(clock,1000);
  updateDesk();
  // Текущая сцена и открытая страница могут различаться. Листать можно без сброса способностей.
  let page, shown=session.scene;
  const fightAt=scenes.length-1;
  const stops=maps.stops;
  const hour=m=>fmt(Math.floor(m/60))+':'+fmt(m%60);
  const meeting=()=>stops.find(stop=>stop.pin===session.venue);
  // Все остановки на одном тракте. Измеряем путь от площади или трактира.
  const origin=()=>stops.find(s=>s.pin===session.origin);
  const duration=(stop,how)=>Math.abs(stop[how]-origin()[how]);
  const partyArrival=stop=>session.departure+duration(stop,session.onFoot?'walk':'sled');
  const byCat=()=>session.onBayun && hasHero('bayun');
  const travelMode=()=>session.onFoot?'пешком':byCat()?'на Баюне':'на санях';
  function travelCard() {
    const options=[];
    for(let m=maps.departure;m<=routeEnd;m+=5)
      options.push(`<option value="${m}" ${session.departure===m?'selected':''}>${hour(m)}</option>`);
    return `<div class="journey">
      <div class="journey-head"><b>${icon('clock')} Игровое время · чч:мм</b>
        <label>Откуда <select data-origin>${stops.filter(s=>['fair','tavern'].includes(s.pin)).map(s=>`<option value="${s.pin}" ${s.pin===session.origin?'selected':''}>${esc(s.name)}</option>`).join('')}</select></label>
        <label>Выход <select data-departure>${options.join('')}</select></label>
        <select data-transport aria-label="Как добираемся"><option value="sled">На санях</option><option value="walk" ${session.onFoot?'selected':''}>Пешком</option>${hasHero('bayun')?`<option value="bayun" ${byCat()?'selected':''}>На Баюне</option>`:''}</select></div>
      ${byCat()?'<p><b>Мягкий вагон.</b> В пути столько же, сколько на санях. Везти или нет, решает Баюн.</p>':''}
      <p>Караван на Санном тракте · ${esc(maps.times.sarpi_pass)} – ${esc(maps.times.frozen_pier)} · ${routeEnd-maps.timeline[0].minute} минут в мире игры. Можно перехватить караван или встретить доставку на месте.</p>
      <div class="journey-grid">${stops.map(stop=>{
        const time=partyArrival(stop);
        const diff=stop.arrival-time;
        return `<button data-stop="${stop.pin}" aria-pressed="${(session.venue||session.origin)===stop.pin}">
          <b>${stop.name}</b><span>Вы ${hour(time)} · Сани ${hour(stop.arrival)}</span>
          <strong class="${diff<0?'late':''}">${diff>0?'Запас '+diff+' мин':diff===0?'Одновременно':'Он раньше на '+(-diff)+' мин'}</strong>
        </button>`;
      }).join('')}</div>
      <small>Время в пути примерное. Считаем до выбранного места. Если не успеваете, перехватите караван дальше по тракту.</small>
    </div>`;
  }
  function changePlan() {
    save();
    if(page==='map'&&!byId('roadMap').hidden) byId('roadMap').innerHTML=travelCard();
    if(page==='story') story();
  }
  const conditions=['В бою','Удержан','Связан','Сдался','Вне боя'];
  // Библиотека хранит все листы. Состав меняет подсказки, бой и бланк инициативы.
  function party(){
    const extra=session.extra.split('+');
    return characters.filter(h=>core.includes(h.id) || extra.includes(h.id==='minimax'?'maximinus':h.id));
  }
  // Минимаксом управляет Мастер, слово ему давать не нужно.
  const players=()=>party().filter(h=>h.id!=='minimax');
  const hasHero=id=>party().some(h=>h.id===id);
  // Реплики персонажей видны отдельно от указаний Мастеру.
  const lines=value=>value.split('\n').map(l=>`<span class="${l.startsWith('—')?'say':'cue'}">${text(l)}</span>`).join('');
  function beatText(beat) {
    const omit = beat.omitIfAbsent;
    const line = omit && !hasHero(omit.hero) ? beat.text.replace(omit.phrase, '') : beat.text;
    return lines(line);
  }
  // Пометки ведущих относятся к открытой сцене и не расходуют приёмы героев.
  const spoke=id=>Boolean(session.spoken[shown]?.[id]);
  function spokenCount(){
    const heroes=players();
    return heroes.filter(h=>spoke(h.id)).length+'/'+heroes.length;
  }
  function spotlights(){
    const scene=scenes[shown], oracle=scene.oracle;
    const previousTurns=session.spoken[shown-1]||{};
    const heroes=players();
    const tracked=heroes.some(h=>previousTurns[h.id]);
    const missed=h=>tracked && !previousTurns[h.id] && !spoke(h.id);
    const cues=scene.chase?.[session.chase]?.questions||{};
    const questions=heroes.sort((a,b)=>Number(missed(b))-Number(missed(a))).map(h=>`<label class="turn">
      <span class="turn-face">${h.portrait?`<img src="${esc(h.portrait)}" alt="">`:getEmblemSvg(h.emblem)}</span>
      <span><b>${esc(h.name||h.player)}${missed(h)?'<small>Дать слово</small>':''}</b>${esc(cues[h.id]||scene.questions[h.id])}</span>
      <input type="checkbox" data-spoke="${esc(h.id)}" aria-label="Уже участвовал в сцене · ${esc(h.name||h.player)}" ${spoke(h.id)?'checked':''}>
    </label>`).join('');
    const oracleHint=hasHero('maximinus')?`<details class="oracle">
      <summary>Минимакс · подсказки Мастеру</summary>
      <div class="folio">
        <p>${esc(cues.minimax||scene.questions.minimax)}</p>
        <p><b>Слоп-принтер.</b> ${esc(oracle.print)}</p>
        <small>Вещь и изъян описывает Минимакс. 18 или больше — изъян пустяковый. От 12 до 17 — мешает. Меньше 12 — больше хлопот, чем пользы.</small>
      </div>
    </details>`:'';
    modal('Кому дать слово',`<div class="turns">
      <div class="phase"><span>${fmt(shown+1)} · ${esc(scene.title)}</span><b data-spoken-count aria-live="polite">${spokenCount()}</b></div>
      <p>Отметьте, кто уже сыграл. Попросите одного из тех, кто пропустил прошлую сцену, принять следующее решение. Вопросы ниже — на случай паузы.</p>
      ${oracleHint}${questions}
    </div>`);
  }
  function partyPicker(inFight=false){
    const names=v=>v.split('+').map(id=>getHeroById(id).player||getHeroById(id).name).join(', ').replace(/, ([^,]+)$/,' и $1');
    const options=lineups[session.size];
    const choose=options.length>1?`<label>Кроме Арчи, Батыра и Трататы
      <select data-extra>${options.map(v=>`<option value="${v}" ${session.extra===v?'selected':''}>${esc(names(v))}</option>`).join('')}</select></label>`:'';
    return `<div class="party-picker">
      <div class="row"><label>За столом
        <select ${inFight?'id="size"':''} data-size aria-label="Игроков за столом">${sizes.map(n=>`<option value="${n}" ${n===session.size?'selected':''}>${partyLabel(n)}</option>`).join('')}</select></label>${choose}</div>
      <div class="party-info" aria-live="polite">${esc(party().map(h=>h.id==='minimax'?h.name+' (Мастер)':h.name||h.player).join(' · '))}</div>
    </div>`;
  }
  function enemyData() {
    // В старых партиях урон привязан к номеру строки. Новая участница идёт последней.
    const size=session.size;
    const allies=guests.filter(g=>!g.leader && g.id!=='lamplighter').slice(0,size-2);
    if(size>=6) allies.push(guests.find(g=>g.id==='lamplighter'));
    return [
      ['Лось',22+6*(size-3),15,'ЛОВ +3, СИЛ +2 · '+guests.find(g=>g.leader).attack+' При 6 ХП предложит сделку.'],
      ...allies.map(g=>[g.title,g.hp,g.ac,'ЛОВ +1, СИЛ +0 · '+g.attack])
    ];
  }
  function fight(){
    const enemyList=enemyData(), size=session.size;
    byId('fight').innerHTML=`<h3>Если началась драка</h3>${partyPicker(true)}
      <p><b>Порядок.</b> Лось отдельно, остальные Гости вместе. Равны — выше ЛОВ, затем жребий. Действие можно отложить до сигнала в этом раунде.${hasHero('minimax')?' У Минимакса своего хода нет. Приём Оракула начинает Максиминус своим действием, Минимакс сразу его доделывает. «Ресет» может попросить любой герой, если согласна вся команда. Он тоже стоит действия.':''}</p>
      <p><b>Захват.</b> Удержать можно петлёй вместо урона, предметом или захватом вблизи (атака по Силе вместо удара). Багор подтягивает. Чтобы он ещё и удержал, нужна опора. Объявите эффект заранее. Свободный союзник рядом тратит действие и связывает удержанного без броска. Цель успела раньше? Действием вырывается, <b>проверка Силы, нужно 12 или больше</b>. Не вышло — остаётся на месте. Освободить друга можно действием без броска. Опутанного лозой Трататы связать нельзя, ветки мешают.</p>
      <p><b>Реакции.</b> Перед уроном спросите Батыра о защите. Кто ударил Арчи вблизи, бросает ближайший d20 с Помехой. Кто съел острое крылышко, получает вдвое меньше урона. Гость может потратить действие и крикнуть «Отпусти!», тогда исступление пройдёт. ${hasHero('sashasana')?'Солнце Сашасаны сразу убирает копию Лося и освобождает всех, кого держат за тень. В свой ход Гости могут начать заново. ':''}${hasHero('maximinus')?'«Капчу» Максиминуса Лось и его копия не пройдут вообще, пусть ищут обход. ':''}${hasHero('bayun')?`Сказка Баюна ссорит двоих Гостей. До его следующего хода их связка не работает.${size>=5?' У Коллекционера спорят головы в мешке, новую он не достанет.':''}${size>=6?' Близнецы спорят о морали. Щит и контратака теперь порознь. Если Баюн срезал Левому щит, у Близнецов КБ 14, пока Левый не поднимет его за действие.':''} `:''}Если Торопыга подсказал следующий ход врага, сыграйте именно его. Только два кубика даже при нескольких Преимуществах. Поддержка на следующий d20 расходуется и на инициативу.</p>
      ${hasHero('bayun')||hasHero('maximinus')?'<p><b>Психический урон.</b> Снимает те же ХП, но броня, щит и парирование от него не спасают. Действует только на тех, кто умеет думать. Копия Лося, големы и предметы урона не получают.'+(hasHero('maximinus')?' <b>Сюрприз.</b> «Рейдж-промптинг» задевает в конусе и своих. На листе Максиминуса об этом не сказано.':'')+(hasHero('bayun')?' <b>Зеркальце.</b> За зайчиком никто из врагов не побежит. Это Баюн так думает, он ведь кот.'+(hasHero('sashasana')?' Зато побежит котёнок Кент.':''):'')+'</p>':''}
      <p><b>Ноль ХП.</b> Герой лежит и пропускает ход. Поднять может только другой игрок. Он тратит действие, друг встаёт с 1 ХП.${hasHero('minimax')?' Пока лежит Максиминус или Минимакс, приёмы Оракула недоступны.':''}</p>
      <div class="enemy"><b>Раунд</b>${stepper('round','раунд')}</div>
      ${enemyList.map(([name,hp,ac,info],i)=>`<div class="enemy"><span><b>${name} · КБ ${ac}</b><small>${info}</small></span>
        <select aria-label="${name} · состояние" data-condition="${i}">${conditions.map((c,k)=>`<option value="${k}" ${k===session.condition[i]?'selected':''}>${c}</option>`).join('')}</select>${stepper(i,name+' · ХП')}</div>`).join('')}
      <p>Когда Лось выбывает из боя, остальные сдаются. ${size===3?'На троих Проша даст запасное зелье на 1d6+2 ХП.':''}</p>`;
    updateEnemies();
  }
  function updateEnemies(){
    const list=enemyData();
    for (const counter of byId('fight').querySelectorAll('[data-number]')){
      const n=counter.dataset.number, round=n==='round', max=round?Infinity:list[n][1];
      const v=round?session.round:Math.max(0,max-(session.injuries[n]||0));
      counter.textContent=round?v:v+'/'+max;
      counter.previousElementSibling.disabled=v<=(round?1:0);
      counter.nextElementSibling.disabled=v>=max;
      counter.closest('.enemy').classList.toggle('out',v===0||(!round&&session.condition[n]>=2));
    }
  }
  const activeUses = ()=>characters.flatMap(h=>h.abilities.flatMap((a,i)=>a.type==='scene'?[h.id+':'+i]:[]));
  function setScene(n) {
    if(n!==session.scene) {
      const keys=activeUses();
      session.sceneUses[session.scene]=keys.filter(k=>runtime.usedAbilities[k]);
      keys.forEach(k=>runtime.usedAbilities[k]=Boolean(session.sceneUses[n]?.includes(k)));
      persistRuntime();
    }
    if(session.scene!==n) session.won=false;
    session.scene=n;
    session.started=true;
    save();
    openScene(n);
  }
  function openScene(n) {
    shown=n;
    const dest='#story/'+(n+1);
    if(location.hash===dest) route(); else location.hash=dest;
  }
  // Ведущий раскрывает только выбранные места. На бумаге видны все варианты.
  // Сначала текст вслух, затем указания.
  const stallPlay=stall=>`<div class="stall-part"><span class="say">${esc(stall.open)}</span>${lines(stall.play)}</div>`;
  const stallSpot=stall=>`<div class="stall-part"><span class="say">${esc(stall.spot)}</span>${lines(stall.react)}</div>`;
  function stallBody(stall){
    const first=session.firstStall===stall.pin;
    const second=session.firstStall&&!first;
    const label=first?'Первая остановка ✓':'Отметить первой';
    return `${stallPlay(stall)}
      ${stall.prize==='shooting'?link(session.shootingPrize?'Приз выдан':'Добавить 1 монету в котёл','data-shooting-prize'+(session.shootingPrize?' disabled':''),'btn gold','coin'):''}
      <div class="order-choice">${second?`<span>Сначала — ${esc(fairPlaces.find(p=>p.id===session.firstStall).name)}</span>`:link(label,`data-first="${stall.pin}" aria-pressed="${first}"`,'textlink','list')}</div>
      <details class="tail-hint" data-second ${second?'open':''}>
        <summary>Вторая остановка · появляется Молчун</summary>
        ${stallSpot(stall)}
        ${link('Молчун убегает',session.started&&session.scene===1&&second?'data-live="2"':'data-scene="2"','textlink','arrow')}
      </details>`;
  }
  // На бумаге лавка — одна строка. Слева забава, справа то, что бывает только на второй остановке.
  function fairTable(stalls){
    return `<div class="fair-print">
      <div class="fair-step"><b>Сначала забава</b> на любой остановке</div>
      <div class="fair-step second"><b>Потом Молчун</b> только на второй остановке</div>
      ${stalls.map(stall=>`<div class="fair-cell"><h3>${esc(stall.title)}<small>☐ первая &nbsp; ☐ вторая</small></h3>${stallPlay(stall)}</div>
        <div class="fair-cell second">${stallSpot(stall)}</div>`).join('')}
    </div>`;
  }
  function fairStops(stalls){
    return `<div class="fair-stops">
      <div class="fair-heading"><h3>Куда пошли герои?</h3>
        <small>${session.firstStall?'Сначала — '+esc(fairPlaces.find(p=>p.id===session.firstStall).name):'Выберите первую остановку'}</small>
      </div>
      ${stalls.map((stall,i)=>`<details class="stall" ${session.stallOpen?.[i]?'open':''}>
        <summary>${esc(stall.title)}${stall.optional?'<small>В запасе</small>':''}</summary>
        <div>${stallBody(stall)}
        </div></details>`).join('')}
    </div>`;
  }
  function sleighArt(){
    return `<button type="button" class="sleigh-art" data-contact-art aria-label="Показать игрокам только иллюстрацию" aria-haspopup="dialog">
      <img class="sleigh-picture" src="${sleigh.picture}" alt="Лось везёт пятерых артистов. За ними по Санному тракту тянется караван красных саней. Со вторых саней горожанам разливают пунш.">
      <span>${icon('expand')} Показать игрокам</span>
    </button>`;
  }
  function sleighSheet(){
    return `<article class="sleigh-sheet folio">
      ${sleighArt()}
      <div class="sleigh-script">
        <p>${text(sleigh.intro)}</p>
        <div class="sleigh-cast">${sleigh.positions.map(part=>`<section>
          <h3>${esc(part.heading)}</h3>
          ${part.lines.map(line=>`<p${line.startsWith('—')?' class="spoken"':''}>${text(line)}</p>`).join('')}
        </section>`).join('')}</div>
      </div>
    </article>`;
  }
  const beatClue=b=>`<div class="beat-clue">${text(b.clue[1])}</div>${link('Показать игрокам',`data-clue="${clues.indexOf(b.clue)}" aria-haspopup="dialog"`,'textlink','letter')}`;
  // Развилка. Играется один столбец, затем общий для всех разговор.
  function fork(ways){
    return `<h3 class="step"><b>Шаг 1</b>Побежали за ним? <small>Играй только один вариант</small></h3>
      <div class="ways${session.chase?' chosen':''}">${Object.entries(ways).map(([id,way])=>`<section class="way${session.chase&&session.chase!==id?' way-off':''}">
        <button type="button" data-chase="${id}" aria-pressed="${session.chase===id}">${esc(way.label)}</button>
        <p class="way-when">${text(way.when)}</p>
        <div class="way-body">${lines(way.text)}</div></section>`).join('')}</div>
      <h3 class="step"><b>Шаг 2</b>Разговор с Молчуном <small>Одинаковый для любого варианта</small></h3>`;
  }
  // Финал в три шага: приехали, чего хотят герои, что под рукой в драке.
  const step=(n,title,note='')=>`<h3 class="step"><b>Шаг ${n}</b>${esc(title)}${note?` <small>${esc(note)}</small>`:''}</h3>`;
  const approach=a=>`${step(2,'Чего хотят герои?')}<div class="approach-cue">${lines(a.text)}</div>
      <div class="ways three">${a.ways.map(way=>`<section class="way"><h4>${esc(way.label)}</h4><div class="way-body">${lines(way.text)}</div></section>`).join('')}</div>
      ${step(3,'Если драка','Бери то, что пригодилось')}`;
  function arrival(s,mode,site){
    const first=s.openings[mode];
    const outdoors=mode==='road'||mode==='ambush';
    return `${step(1,'Обоз приехал')}<div class="chase-options row arrival" role="group" aria-label="Начало встречи с Гостями">
      ${Object.entries(s.openings).map(([id,entry])=>`<button type="button" class="btn" data-arrival="${id}" aria-pressed="${id===mode}">${esc(entry.label)}</button>`).join('')}
      </div>
      <div class="arrival-copy" aria-live="polite">
        ${outdoors?`<blockquote class="read"><div class="cap">Вслух · Праздник к нам приходит</div>${esc(s.caravan)}${site.inTown?' '+esc(s.welcome):''}</blockquote>`:''}
        ${outdoors?`<div class="sleigh-preview">${sleighArt()}
          ${link('Кто где на санях','data-modal="sleigh" aria-haspopup="dialog"','textlink','book')}
        </div>`:''}
        <blockquote class="read"><div class="cap">Вслух · ${esc(first.label)}</div>${esc(first.read||s.read)}</blockquote>
        <p class="arrival-cue">${lines(first.gm)}</p>
      </div>`;
  }
  function story(){
    const s=scenes[shown], current=session.scene===shown, last=shown===scenes.length-1;
    const place=meeting()||origin();
    const mode=last&&(Object.hasOwn(s.openings,session.arrivalMode)?session.arrivalMode:place.pin==='tavern'?'tavern':'road');
    const site=s.chase?stops.find(stop=>stop.pin===s.chase[session.chase]?.pin)
      :mode==='tavern'?stops.find(stop=>stop.pin==='tavern'):(s.planning||last)&&place;
    const gameTime=s.gameTime||hour(s.planning?session.departure:Math.max(site.arrival,partyArrival(site)));
    byId('toc').innerHTML=scenes.map((item,n)=>`${scenes[n-1]?.act!==item.act?`<div class="cap">${roman[item.act-1]} · ${chapters[item.act-1]}</div>`:''}
      <button data-scene="${n}" ${n===shown?'aria-current="step"':''} class="${session.scene===n?'active':''}">
      <small>${n===session.scene?'◆':fmt(n+1)}</small><span>${esc(item.title)}</span><small>${item.minutes}′</small></button>`).join('');
    byId('sceneSelect').innerHTML=scenes.map((it,i)=>`<option value="${i}" ${shown===i?'selected':''}>${i+1}. ${esc(it.title)}</option>`).join('');
    byId('scene').innerHTML=`<div class="meta"><span class="cap">Акт ${roman[s.act-1]} · Сцена ${shown+1} / ${scenes.length} · ${s.minutes} мин</span>
      ${link(esc(site?site.name:s.location),'data-place="'+(site?site.pin:s.pin)+'" data-area="'+(s.area||'city')+'"','textlink','pin')}</div>
      <div class="${s.npc?'contact-intro':''}">
        ${s.npc?contactImage(s):''}
        <div>${s.npc?contactHead(s,'h2'):`<h2>${esc(s.title)}</h2>`}<p class="goal">${esc(s.goal)}</p>
          <div class="pace"><b>В игре ${esc(gameTime)} · за столом до ${planEnd[shown]}-й минуты</b> ${esc(s.pace)}
            ${current?'<strong data-pace hidden></strong>':''}</div>
        </div>
      </div>
      <div class="story"><div class="cap">Что происходит</div>${beatText(s.story)}</div>
      <div class="masters"><div class="cap">Мастер</div>${lines(s.master)}</div>
      <div class="meta play-controls">
      ${current?'<div class="cap">◆ За столом</div>':link('Вести эту сцену','data-live="'+shown+'"','textlink','play')}
      <button type="button" class="textlink" data-modal="turns">${icon('party')} Кому слово <span data-spoken-count>${spokenCount()}</span></button>
      ${last?link('Последние гости','data-modal="guests"','textlink','party')+link('Мешок · d6','data-modal="bag"','textlink','d6'):''}
      ${shown>0?link('Показать улику','data-modal="clues"','textlink','letter'):''}</div>
      <button class="evidence" data-modal="notes" id="evidence" hidden></button>
      ${s.planning?travelCard():''}
      ${last?arrival(s,mode,site):s.read?`<blockquote class="read"><div class="cap">Прочитать вслух</div>${esc(s.read)}</blockquote>`:''}
      ${s.stalls?fairStops(s.stalls)+fairTable(s.stalls):''}
      ${s.chase?fork(s.chase):''}
      ${s.approach?approach(s.approach):''}
      <div class="beats${s.asks?' talk':s.approach?' handy':''}">${s.beats.filter(b=>(!b.hero||hasHero(b.hero))&&(!b.minPlayers||session.size>=b.minPlayers)).map(b=>`<section class="beat"><h3>${esc(b.title)}</h3>${b.clueFirst?beatClue(b):''}<p>${beatText(b)}</p>
        ${b.clue&&!b.clueFirst?beatClue(b):''}
        ${b.fyi && hasHero(b.fyi)?'<button type="button" data-fyi class="fyi-link" aria-haspopup="dialog"><b>FYI</b><span>После знакомства · показать игрокам</span></button>':''}</section>`).join('')}
        ${s.asks?`<section class="asks"><h3>Если спросят</h3>${s.asks.map(({q,a})=>`<p><b>«${esc(q)}»</b>${lines(a)}</p>`).join('')}</section>`:''}</div>
      ${s.choice?`<blockquote class="read"><div class="cap">Вслух · ${esc(s.choice.title)}</div>${text(s.choice.text)}</blockquote>`:''}
      ${s.lines.length?`<div class="voices">${s.lines.map(l=>`<div class="pair">${face(l.who)}<p><b>${esc(l.who)}</b>«${esc(l.text)}»</p></div>`).join('')}</div>`:''}
      ${shown===fightAt?'<div class="fight" id="fight"></div>':''}
      ${s.exit?`<div class="outro"><div class="cap">${esc(s.exitWhen)}</div>${esc(s.exit)}</div>`:''}
      <div class="scene-bottom">${shown?link('Назад','data-scene="'+(shown-1)+'"','textlink','back'):link('Подготовка','data-modal="prep"','textlink','list')}
      ${last?link('Объявить победу','data-modal="finish"','btn gold','crown'):link(current?'Следующая сцена':'Листать дальше',(current?'data-live':'data-scene')+'="'+(shown+1)+'"','btn gold')}</div>`;
    if(s.npc) updateContacts();
    if(shown===fightAt) fight();
    byId('scene').querySelectorAll('.stall').forEach((el,i)=>{
      el.ontoggle=()=>{
        if(!el.isConnected || Boolean(session.stallOpen?.[i])===el.open) return;
        session.stallOpen??={};
        session.stallOpen[i]=el.open;
        save();
      };
    });
    paceHint();
    evidence();
  }

  function evidence() {
    const btn=byId('evidence');
    if(!btn) return;
    btn.hidden=!checked().length;
    btn.textContent=checked().join('  ·  ');
  }

  // Все сцены по порядку, с открытыми прилавками и подписями вместо списков.
  function adventureSheets(only) {
    const saved=shown, sheets=[];
    for(shown=0; shown<scenes.length; shown++) {
      if(only!==undefined && shown!==only) continue;
      story();
      const sheet=byId('scene').cloneNode(true);
      sheet.querySelectorAll('.stall').forEach(el=>el.open=true);
      sheet.removeAttribute('id');
      sheet.querySelectorAll('[id]').forEach(el=>el.removeAttribute('id'));
      // Бой ведут с экрана. На бумаге числа банды стоят на карточках Гостей.
      sheet.querySelector('.fight')?.remove();
      sheets.push(sheet);
    }
    shown=saved;
    story();
    return sheets;
  }

  // Материалы для печати. Игрокам и Мастерам отдельно, чтобы секреты не попали в одну стопку.
  // Карта вставляется картинкой, чтобы её градиенты не спутались с картой на экране.
  const mapPicture=map=>`<img alt="${esc(map.title)}" src="data:image/svg+xml,${encodeURIComponent(map.players)}">`;
  const directoryPage=(title,cards)=>`<section class="directory"><div class="directory-head"><h1>${title}</h1></div>${cards}</section>`;
  const packs={
    players:{title:'Игрокам',hint:'Без подсказок Мастерам. Листы с секретами раздайте лично в руки.',items:{
      sheets:['Листы героев',()=>players().length+' '+(players().length<5?'листа':'листов')+', по составу вечера'+(hasHero('minimax')?', и лист Минимакса для Мастера':''),
        ()=>party().map(h=>renderSheetHtml(h,characters.indexOf(h),{forPrintAll:true}))
          // Свободное место внизу листа занимают строчки для записей.
          .map(html=>html.replace(/<\/div>\s*<\/article>\s*$/,'<div class="pack-notes"><span>Заметки</span></div></div></article>'))],
      maps:['Карты','ярмарка и город, два листа. Город отдайте в третьей сцене',
        ()=>[maps.fair,maps].map(m=>`<section class="pack-map">${mapPicture(m)}</section>`)]
    }},
    masters:{title:'Мастерам',hint:'Здесь все секреты и подсказки. Игрокам не показывайте.',items:{
      story:['Сценарий','пять сцен, каждая на своей странице',adventureSheets],
      guests:['Последние гости','карточки банды с ХП и атаками',()=>[directoryPage('Последние гости',guestCards())]],
      sleigh:['Первые сани','кто где сидит',()=>[`<section class="pack-sleigh"><h1>${esc(sleigh.title)}</h1>${sleighSheet()}</section>`]],
      bag:['Мешок Коллекционера','шесть голов на d6',()=>[`<section class="folio pack-bag"><h1>Мешок Коллекционера</h1>
        <p>Вместо обычной атаки Коллекционер достаёт одну голову. Брось d6.</p>
        <ol>${heads.map(h=>`<li><b>${esc(h.name)}.</b> ${esc(h.effect)}<i>${esc(h.line)}</i></li>`).join('')}</ol></section>`]],
      residents:['Жители Черноморозья','Проша и Молчун',()=>[directoryPage('Жители Черноморозья',residentCards())]],
      clues:['Улики','разрежьте и отдайте игрокам в нужный момент',
        ()=>[`<section class="pack-clues">${clues.map(([name,message])=>`<div><small>${esc(name)}</small><div class="folio clue">${text(message)}</div></div>`).join('')}</section>`]]
    }}
  };
  const packModal=()=>`<div class="pop-text pack">
    ${partyPicker()}
    ${Object.entries(packs).map(([id,p])=>`<fieldset data-pack="${id}"><legend>${p.title}</legend><p><small>${p.hint}</small></p>
      ${Object.entries(p.items).map(([key,[name,note]])=>`<label><input type="checkbox" value="${key}" checked><span>${name}<small>${typeof note==='function'?note():note}</small></span></label>`).join('')}
      ${link('Напечатать только это',`data-print-pack="${id}"`,'textlink','print')}</fieldset>`).join('')}
    <p>${link('Сохранить всё одним PDF или напечатать','data-print-pack="all"','btn gold','print')}</p>
    <p><small>Сначала листы игроков, за ними материалы Мастеров с секретами. Не перепутайте стопки. Откроется окно печати. Чтобы сохранить файл, выберите в списке принтеров «Сохранить как PDF».</small></p></div>`;
  // Рисунки в полном размере и карты из десятков слоёв раздувают PDF до сотни мегабайт.
  // Для бумаги хватает 300 точек на дюйм.
  async function lighter(img){
    const map=img.src.startsWith('data:image/svg'), wide=img.naturalWidth>img.naturalHeight*1.5;
    const scale=map?3200/img.naturalWidth:Math.min(1,(wide?2200:700)/img.naturalWidth);
    const canvas=document.createElement('canvas');
    canvas.width=Math.round(img.naturalWidth*scale); canvas.height=Math.round(img.naturalHeight*scale);
    const c=canvas.getContext('2d');
    c.fillStyle='#fff'; c.fillRect(0,0,canvas.width,canvas.height);
    c.drawImage(img,0,0,canvas.width,canvas.height);
    img.src=canvas.toDataURL('image/jpeg',.9);
    await img.decode();
  }
  // Части идут подряд в одном документе. Каждая часть — набор и отмеченные в нём материалы.
  async function printPack(parts,only) {
    const pack=document.createElement('div');
    pack.id='printPack';
    for(const [id,keys] of parts) for(const key of keys) for(const page of packs[id].items[key][2](only)) {
      const sheet=document.createElement('div');
      sheet.className='pack-page pack-'+key;
      if(typeof page==='string') sheet.innerHTML=page; else sheet.append(page);
      pack.append(sheet);
    }
    book.append(pack);
    updateContacts();
    await Promise.all([...pack.querySelectorAll('img')].map(img=>img.decode().then(()=>lighter(img)).catch(()=>{})));
    // Название вкладки становится именем файла PDF.
    const title=document.title;
    document.title=document.body.dataset.bookName+' — '+(parts.length>1?'всё для печати':packs[parts[0][0]].title.toLowerCase());
    window.addEventListener('afterprint',()=>{pack.remove();document.title=title},{once:true});
    window.print();
  }

  // Каждая улика открывается отдельно от подсказок Мастерам.
  const clues=scenes.flatMap(s=>s.beats.filter(b=>b.clue).map(b=>b.clue));
  const flags=['Есть расписка','Увидели слежку','Молчуна догнали','Молчун в укрытии','Засада готова','Горожане в безопасности'];
  const checked=()=>flags.filter((_,i)=>session.flags[i]);
  function notesFile(){
    const content=['# '+document.body.dataset.bookName+' · Итоги партии',scenes[session.scene].title,
      byId('desk').querySelector('[data-time]').textContent+' · '+bonusText(),
      checked().join(' · '),origin().name+' · '+hour(session.departure)+' · '+travelMode()+' · '+(meeting()?.name||'место не выбрано'),
      session.won?'Вы победили!':'',session.notes].join('\n\n');
    triggerDownload('new-year-notes.md',content,'text/markdown;charset=utf-8');
  }
  function modal(title,content) {
    byId('popupTitle').textContent=title;
    body.innerHTML=content;
    popup.scrollTop=0;
    if(!popup.open) popup.showModal();
    byId('dismiss').focus({preventScroll:true});
  }
  const notesFields=()=>`<div class="checks">${flags.map((name,i)=>`<label><input type="checkbox" data-flag="${i}" ${session.flags[i]?'checked':''}>${name}</label>`).join('')}</div>
    <textarea class="notes" aria-label="Заметки партии" placeholder="Как вас узнало Черноморозье? Как встретили сани? Кто с кем в сговоре?">${esc(session.notes)}</textarea>
    <div class="row">${link('Скачать записи','id="saveNotes"','btn','download')}<small id="saveStatus">${memoryOnly?'До закрытия вкладки':'Сохраняются в этом браузере'}</small></div>`;
  const heads=guests.find(g=>g.id==='collector').heads;
  function bagResult(){
    const roll=session.bagRoll;
    if(!roll) return '<p>Можно бросить свой кубик и выбрать номер ниже.</p>';
    const head=heads.find(h=>h.id===roll.id);
    return `<strong>${roll.die} · ${roll.relief?'Лекарь уже помог → ':''}${esc(head.name)}</strong>
      <p>${esc(head.effect)}</p><blockquote>${esc(head.line)}</blockquote>`;
  }
  function drawHead(die){
    const head=heads[die-1];
    const relief=head.id==='healer'&&Boolean(session.healerUsed);
    session.bagRoll={die,relief,id:relief?'boris':head.id};
    save();
    byId('headResult').innerHTML=bagResult();
    body.querySelectorAll('[data-head]').forEach(btn=>btn.setAttribute('aria-pressed',String(+btn.dataset.head===die)));
    byId('headResult').scrollIntoView({block:'nearest'});
  }
  // В сценарии те же карточки открываются поверх текущей сцены.
  function residentCards(){
    const [name,role,description]=prosha;
    return `<div class="cast">
      <article class="folio contact"><div class="contact-intro">
        <button type="button" class="contact-art" data-contact-art aria-haspopup="dialog" aria-label="Показать портрет · ${name}">
          ${face(name)}${icon('search')}</button>
        <div><h3>${name}</h3><p class="occupation">${role}</p><p>${description}</p></div>
      </div>
      <div class="at-table">
        <p>В трактире Проша выдвигает Батыру стул. И ещё один — для мешка.</p>
        <blockquote>— Вам как обычно?</blockquote>
        <p>Кивает, делает два шага к кухне и возвращается.</p>
        <blockquote>— Простите, а как у вас обычно?</blockquote>
      </div></article>
      ${contacts.map(s=>`<article class="folio contact">
          <div class="contact-intro">${contactImage(s)}
            <div>${contactHead(s,'h3')}
              <p>${esc(s.npc.description)}</p><blockquote>«${esc(s.npc.quote)}»</blockquote>
            </div>
          </div>${contactAbility(s,true)}</article>`).join('')}</div>`;
  }
  function guestCards(){
    const stats=g=>{
      const [boss,...band]=enemyData(), enemy=g.leader?boss:band.find(([title])=>title===g.title);
      return enemy?`<b>${enemy[1]} ХП · КБ ${enemy[2]}</b> · ${enemy[3]}`:'Вступает в бой, только если игроков больше.';
    };
    return `<div class="guest-book">
        ${guests.map(g=>`<article class="folio guest-entry" data-guest="${g.id}">
          <div class="guest-profile">
            ${contactImage({title:g.title,npc:g})}
            <div>
              <div class="guest-title"><h3>${esc(g.title)}</h3>
              ${g.leader?'<span>Главарь</span>':g.solo?'<span>Без напарника</span>':''}</div>
              <p class="guest-race">${esc(g.race || "Раса пока не выбрана")}</p>
              ${g.opponent?`<p class="guest-rival">Двойник · ${esc(g.opponent)}</p>`:''}
              ${g.partner?`<p class="guest-partner">${esc(g.partnerLabel||'Напарник')} · ${esc(g.partner)} <span>«${esc(g.comboName)}»</span></p>`:''}
            </div>
          </div>
          <p class="guest-stats">${stats(g)}</p>
          <p>${esc(g.description)}</p>
          ${g.heads?`<p>Вместо атаки достаёт одну голову на d6. Фехтовальщик, лекарь, маг, Боря, оперная певица или шулер.</p>
            ${link('Открыть мешок · d6','data-modal="bag"','btn gold','d6')}`:
            `<ul>${g.moves.map(move=>`<li>${text(move)}</li>`).join('')}</ul>`}
          <p class="guest-cue">${esc(g.cue)}</p>
          ${g.quote?`<blockquote>${esc(g.quote)}</blockquote>`:''}
          ${Array.isArray(g.combo)?`<ul>${g.combo.map(step=>`<li>${text(step)}</li>`).join('')}</ul>`:g.combo?`<p>${esc(g.combo)}</p>`:''}
        </article>`).join('')}
      </div>`;
  }
  function directory(group,title){
    const residents=group==='residents';
    byId(group).innerHTML=`<div class="directory-head">
      <h1>${title}</h1>
      <div class="row">
        <a class="textlink" href="#story/${residents?contactAt+1:fightAt+1}">${residents?'К встрече с Молчуном':'К встрече с караваном'} ${icon('arrow')}</a>
        ${link('Печать карточек','data-print','btn','print')}
      </div>
    </div>${residents?residentCards():guestCards()}`;
    if(residents) updateContacts();
  }
  function showModal(kind) {
    if(kind==='turns') {
      spotlights();
    } else if(kind==='sleigh'){
      modal(sleigh.title,sleighSheet()+`<div class="row guest-actions">
        ${link('Печать расстановки','data-print','btn','print')}
      </div>`);
    } else if(kind==='printing'){
      modal('Печать сценария',`<div class="pop-text">
        <p>Материал для Мастера. Проверьте состав, от него зависят подсказки в сценах.</p>
        ${partyPicker()}
        ${link('Только открытая сцена','id="printOne"','btn','print')}
        ${link('Весь сценарий','id="printBook"','btn','print')}
        ${link('Все материалы для печати','data-modal="pack"','btn gold','print')}</div>`);
    } else if(kind==='pack'){
      modal('Материалы для печати',packModal());
    } else if(kind==='clues'){
      modal('Улики для игроков',`<div class="pop-text">${clues.map(([name],i)=>link(name,`data-clue="${i}"`,'btn','letter')).join('')}</div>`);
    } else if(kind==='notes'){
      modal('Заметки Мастеров',`<div class="pop-text">${notesFields()}</div>`);
    } else if(kind==='finish'){
      if(session.scene===fightAt){session.won=true;running(false)}
      modal('Черноморозье',`<div class="victory">${icon('crown')}
        <div class="winners">${party().map(h=>`<span class="pc-portrait">${portraitWithCrest(h)}</span>`).join('')}</div>
        <h2>Вы победили!</h2><p>Вы прошли игру. Молодцы!</p></div>`);
    } else if(kind==='table'){
      modal('Игровой стол',`<div class="desk">${toolMarkup}${link('Управление партией','data-modal="session"')}</div>`);
      updateDesk();
    } else if(kind==='bag'){
      modal('Мешок Коллекционера',`<div class="guest-bag">
        <p>В свой ход Коллекционер выбирает обычную атаку или одну голову. Брось d6 один раз. Головы могут спорить весь бой.</p>
        ${link('Достать голову · d6','data-roll-head','btn gold','d6')}
        <div class="folio" id="headResult" role="status">${bagResult()}</div>
        <label><input type="checkbox" data-healer ${session.healerUsed?'checked':''}>Лекарь уже помог в этом бою</label>
        <div class="heads">${heads.map((h,i)=>`<button type="button" data-head="${i+1}" aria-pressed="${session.bagRoll?.die===i+1}">
          <span>${i+1}</span><span><strong>${esc(h.name)}</strong>${esc(h.effect)}</span></button>`).join('')}</div>
        <small>Значения урона, лечения и сложности пока пробные.</small>
        <div class="row guest-actions">${link('Последние гости','data-modal="guests"','textlink','back')}${link('Печать','data-print','btn','print')}</div>
      </div>`);
    } else if(kind==='guests'){
      if(page==='guests') return popup.close();
      modal('Последние гости',guestCards()+`<div class="row guest-actions">
        ${link('Жители Черноморозья','data-modal="cast"','textlink','back')}
        ${link('Печать карточек','data-print','btn','print')}
      </div>`);
    } else if(kind==='cast'){
      modal('Жители Черноморозья',link('Последние гости','data-modal="guests"','btn gold','masks')+residentCards());
      updateContacts();
    } else if(kind==='prep'){
      modal('Перед игрой',`<div class="pop-text">
        <h3>Состав на вечер</h3>
        ${partyPicker()}
        <p>Основа отряда — Арчи, Батыр и Тратата. Остальных добавьте в списке. За Минимакса играет второй Мастер, шкатулка всегда приходит вместе с Максиминусом. Состав можно поменять перед боем.</p>
        <h3>Наедине с Мастерами</h3>
        <p>После вспышки на ярмарке отряд принимают за «Последних гостей». Лось платит Молчуну за новости. Связной поспешил доложить о самозванцах. По последнему вопросу Лося он понял, что теперь опасно и ему самому. Настоящие Гости хотят инсценировать свои похороны, выдав тела героев за свои.</p>
        <p>Лось везёт в санях пятерых подчинённых. Для города все они из службы доставки «Николы Пуншотворца». Компания найдёт любого получателя. Если герои спрячутся, пунш доставят сами Гости. За обозом всегда идут местные с кружками. Где и как встретить банду, решают игроки.</p>
        <h3>До старта</h3>
        <p><b>Роли.</b> Кого играть и за чем следить, написано в начале каждой сцены. Кто что берёт, решите между собой. Не забывайте про время и монеты.</p>
        <p>Приготовьте бумагу и карандаш для расписки, кубики и горсть монет для общего котла. Можно открыть d20 в шапке.</p>
        <p>До проверки назовите сложность и последствия, дайте Тратате секунду. Если играет Максиминус, после удачной атаки оставьте паузу для Минимакса. Сразу называйте, что предмет даёт и сколько продержится.</p>
        <p><b>Кому слово.</b> Отмечайте, кто успел сыграть. Пока один целится, сосед может заметить палку хозяина, а третий — человека в шапке. На следующей остановке передайте слово остальным. В окне есть вопросы героям и примеры ответов Оракула.</p>
        <p>Отправьте каждому его лист через «Персонажи → Отряд героев → Экспорт → Личный HTML игроку». Для печати выберите режим игрока. Книга целиком содержит секреты. Раздайте героям три минуты на чтение.</p>
        <h3>Сколько времени есть</h3>
        <p><b>За столом</b> у вас ${planned} минут и ещё ${reserve} в запасе. Встречу с бандой начните на ${planEnd[fightAt-1]}-й минуте, самое позднее на ${planEnd[fightAt-1]+reserve}-й. На саму встречу заложено ${scenes.at(-1).minutes} минут.</p>
        <p><b>В Черноморозье</b> вспышка в ${scenes[0].gameTime}. Караван проходит Скальный Прижим в ${maps.times.sarpi_pass}, ёлку в ${maps.times.fair} и прибывает в порт в ${maps.times.frozen_pier}. Ползунок на карте показывает путь саней. Таймер партии идёт отдельно.</p>
        <p>На карте нажмите «Мастерам» и откройте нужную лавку. Отметьте первую остановку. На второй покажите слежку. В сцене 3 выберите, что сделали герои. Если Молчуна не поймали, Проша сам пригласит их в трактир. Дайте отряду заказать «как обычно». Только потом сосед за спиной попросит соль. В пятой сцене выберите начало встречи. В печать попадёт выбранный вариант.</p>
        <p>Когда отряд в безопасности, нажмите «Объявить победу». Таймер остановится. На экране останется поздравление для игроков.</p>
        <h3>Гостинцы от Проши</h3>
        <p>На старте общий котёл пуст. Прибавляйте по монете за находчивость, отыгрыш и подвиги. Одна монета даёт один переброс. Подготовьте к чаю пирог и три свёртка на всех, например мандарины, орехи, шоколад. Пирог достаётся всем в любом случае. За 1, 3 и 5 оставшихся монет откройте по свёртку, максимум три.</p>
        <p>Сцены в оглавлении можно листать свободно. Нажмите «Вести эту сцену», чтобы перенести туда игру. Сценовые трюки обновятся, потраченные козыри останутся потраченными.</p>
        ${link('Открыть листы','data-board','btn gold','party')}
        </div>`);
    } else if(kind==='session'){
      modal('Управление партией',`<div class="pop-text"><h3>${esc(scenes[session.scene].title)}</h3><p>${bonusText()} Время, заметки и счётчики хранятся локально. На другом устройстве они не обновятся.</p>
        ${link('К текущей сцене',`data-scene="${session.scene}"`,'btn gold')}
        ${link('Скачать заметки','id="saveNotes"','btn','download')}
        ${link('Скачать игру с правками героев','id="saveGame"','btn','download')}
        <p><small>Копия для Мастеров содержит все секреты. Счётчики и заметки в неё не входят.</small></p>
        <hr><button class="btn danger" data-modal="reset">Начать новую партию</button></div>`);
    } else if(kind==='reset'){
      modal('Начать заново?',`<div class="pop-text"><p>Время, монеты, здоровье и приёмы вернутся к начальным значениям. Заметки и журнал бросков очистятся. Правки листов останутся.</p>
        <div class="row">${link('Скачать записи','id="saveNotes"','btn','download')}<button class="btn danger" id="resetGame">Сбросить партию</button></div></div>`);
    }
  }
  function showClue(n) {
    const [name,message]=clues[n];
    modal(name,`<div class="folio clue">${text(message)}</div><div class="row">${link('Печать','data-print','btn','print')}</div>`);
  }

  // Публичная карта всегда открывается первой. Масштаб задаёт ширину настоящего SVG.
  const pan=byId('pan'), drawing=byId('drawing'), slider=byId('caravanTime');
  let zoom=1, pendingPlace, pendingArea, drag=null;
  let mapArea='fair', mapLayer='players';
  const cityVisible=()=>session.cityVisible??(session.scene>=2);
  const activeMap=()=>mapArea==='fair'?maps.fair:maps;
  // Значок и вся лавка под ним — одна кнопка. У игроков остаётся чистый рисунок.
  const mapPage=byId('map'), fairFloat=byId('fairFloat'), fairCard=byId('fairCard');
  const fairPlaces=maps.fair.places;
  const fairSymbols={
    stage:'<path d="m3 18 12-12 3 3-12 12zM12 9l3 3M6 2v6M3 5h6m10 9v6m-3-3h6M20 2v3m-1.5-1.5h3"/>',
    citrus:'<path d="M12 8C-1 3 0 22 12 21 24 22 25 4 12 8ZM12 8Q8 8 8 3M12 7Q12 1 20 2q-1 6-8 5ZM6.5 14q0-2 2-3"/>',
    shooting:'<circle cx="11" cy="13" r="9"/><circle cx="11" cy="13" r="5"/><path d="m11 13 7-7m-1 1V4l4-3v3h2l-3 3z"/>',
    sculpture:'<path d="M12 2v20M8 5l4 3 4-3M8 19l4-3 4 3M3 7l18 10M3 17 21 7M3 11l4-2-1-4m12 0-1 4 4 2M3 13l4 2-1 4m12 0-1-4 4-2"/>',
    punch:'<path d="M3 9h14v5a6 6 0 0 1-6 6H9a6 6 0 0 1-6-6zM17 11h2a3 3 0 0 1 0 6h-2M2 22h18M7 6c2-2-2-2 0-4M12 6c2-2-2-2 0-4"/>',
    masks:'<path d="M2 6q5-3 10 0 5-3 10 0c0 7-3 13-7 11l-3-3-3 3C5 19 2 13 2 6Zm3 3q4 0 5 3-4 2-5-3Zm14 0q-4 0-5 3 4 2 5-3Z"/>',
    deer:'<path d="M9 10C4 10 2 7 2 3m5 6L6 2m9 8c5 0 7-3 7-7m-5 6 1-7M9 12l-5-1q0 4 4 4l2 5q2 3 4 0l2-5q4 0 4-4l-5 1q-3-3-6 0Zm2 6h2"/>'
  };
  const fairIcon=id=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${fairSymbols[id]}</svg>`;
  function fairButtons(gm){
    return fairPlaces.map(p=>{
      const [x,y]=p.xy, [dx,dy]=p.pin;
      return `<button class="fair-pin" type="button" data-fair="${p.id}" aria-expanded="false" aria-controls="fairCard"
        aria-label="${esc(p.name)}" style="left:${x/16}%;top:${(y+12)*100/1131}%;--dx:${50+dx/2.6}%;--dy:${50+(dy-12)/2.2}%">
        ${gm?`<span class="seal">${fairIcon(p.id)}</span>`:''}</button>`;
    }).join('');
  }
  function closeFair(restore=false){
    if(fairFloat.hidden) return;
    const btn=drawing.querySelector('[aria-expanded="true"]');
    btn?.setAttribute('aria-expanded','false');
    fairFloat.hidden=true;
    fairCard.replaceChildren();
    if(restore) btn?.focus({preventScroll:true});
  }
  function fairContent(p){
    const n=scenes.findIndex(s=>s.area==='fair' && [...s.beats,...(s.stalls||[])].some(item=>item.pin===p.id));
    const scene=scenes[n], gm=mapLayer==='gm';
    const stall=scene.stalls?.find(s=>s.pin===p.id);
    const beats=scene.beats.filter(b=>b.pin===p.id);
    const head=`<header>
      <span class="fair-emblem">${fairIcon(p.id)}</span>
      <div><div class="cap">${gm?'Сцена '+(n+1)+' · '+scene.gameTime:'Старая площадь'}</div><h2 id="fairName">${esc(p.name)}</h2></div>
      <button class="quiet" type="button" data-fair-close aria-label="Закрыть карточку">${icon('x')}</button>
    </header>`;
    const zoomHere=link('Приблизить','data-near="'+p.id+'"','textlink','search');
    if(!gm) return head+`<div class="fair-content"><p>${esc(p.info)}</p>${zoomHere}</div>`;
    const body=stall ? stallBody(stall) : beats.map(b=>
      `<div><p>${beatText(b)}</p>
      ${b.clue?link('Показать игрокам',`data-clue="${clues.indexOf(b.clue)}" aria-haspopup="dialog"`,'btn gold','letter'):''}</div>`
    ).join('');
    return head+`<div class="fair-content">
      ${p.id==='stage'?`<p>${esc(p.gm)}</p>
        <details><summary>Новогодний фокус</summary><p>${text(scene.read)}</p></details>`:''}
      ${body}
      ${p.id==='punch'?`<p class="fair-aside">${esc(p.gm)}</p>`:''}
      <footer>${zoomHere}${link('К сцене '+(n+1),'data-scene="'+n+'"','textlink','arrow')}</footer></div>`;
  }
  function selectFair(btn,keyboard){
    const open=btn.getAttribute('aria-expanded')==='true';
    closeFair();
    if(open) return;
    const place=fairPlaces.find(p=>p.id===btn.dataset.fair);
    btn.setAttribute('aria-expanded','true');
    const r=btn.getBoundingClientRect();
    fairFloat.classList.toggle('from-left',r.left+r.width/2>innerWidth/2);
    fairCard.innerHTML=fairContent(place);
    fairFloat.hidden=false;
    fairCard.scrollTop=0;
    if(keyboard) fairCard.focus({preventScroll:true});
    if(getComputedStyle(fairFloat).position!=='absolute' && fairCard.getBoundingClientRect().top>innerHeight*.64)
      fairCard.scrollIntoView({block:'center'});
  }
  function fitMap(fit){
    mapPage.classList.toggle('map-fit',fit);
    const button=byId('mapFit');
    button.setAttribute('aria-pressed',String(fit));
    button.title=fit?'Вернуться к книге':'Показать карту целиком';
    button.setAttribute('aria-label',button.title);
    button.innerHTML=icon(fit?'collapse':'expand');
    if(page==='map') changeZoom(1,0,0);
  }
  document.addEventListener('keydown',e=>{
    if(page!=='map'||popup.open||e.key!=='Escape') return;
    if(!fairFloat.hidden) closeFair(true);
    else if(mapPage.classList.contains('map-fit')) fitMap(false);
  });
  const schedule=maps.timeline.filter(p=>p.name);
  slider.min=schedule[0].minute;
  slider.max=schedule.at(-1).minute;
  slider.value=slider.min;
  // Просмотр поездки не переводит часы партии и не переносит место засады.
  function previewCaravan(minute, follow=false) {
    const sled=drawing.querySelector('#ink-sleigh');
    if(!sled) return;
    slider.value=minute;
    const next=maps.timeline.findIndex(p=>p.minute>=minute);
    const b=maps.timeline[next], a=maps.timeline[next-1]||b;
    const t=a===b?0:(minute-a.minute)/(b.minute-a.minute);
    const [x,y]=a.xy.map((n,i)=>n+t*(b.xy[i]-n));
    sled.setAttribute('transform',`translate(${x} ${y})`);
    const destination=schedule.find(p=>p.minute>=minute);
    const where=destination.minute===minute?destination.name:'Дальше · '+destination.name;
    byId('caravanClock').textContent=hour(minute);
    byId('caravanPlace').textContent=where;
    slider.setAttribute('aria-valuetext',hour(minute)+' · '+where);
    if(follow&&zoom>1) changeZoom(zoom,x/1600,y/1131);
  }
  slider.addEventListener('input',()=>previewCaravan(slider.valueAsNumber,true));
  function changeZoom(value,x,y){
    const cx=x??((pan.scrollLeft+pan.clientWidth/2)/drawing.offsetWidth);
    const cy=y??((pan.scrollTop+pan.clientHeight/2)/drawing.offsetHeight);
    zoom=Math.min(8,Math.max(1,value));
    drawing.style.width=zoom*100+'%';
    pan.classList.toggle('can-pan',zoom>1);
    byId('zoomValue').textContent=Math.round(zoom*100)+'%';
    pan.scrollLeft=cx*drawing.offsetWidth-pan.clientWidth/2;
    pan.scrollTop=cy*drawing.offsetHeight-pan.clientHeight/2;
    if(zoom===1) {
      drawing.querySelector('.target')?.remove();
      byId('places').querySelector('[aria-current]')?.removeAttribute('aria-current');
    }
  }
  function showMap(layer,area=mapArea) {
    const gm=layer==='gm';
    const locked=!cityVisible();
    if(!gm&&locked) area='fair';
    closeFair();
    const fair=area==='fair';
    if(!fair&&mapPage.classList.contains('map-fit')) fitMap(false);
    mapPage.classList.toggle('fair-view',fair);
    byId('mapFit').hidden=!fair;
    byId('fairGuide').hidden=!fair;
    byId('fairGuide').textContent=gm?'Нажмите на значок, чтобы открыть сцену':'Выберите место на рисунке';
    pan.setAttribute('aria-label',fair?'Старая площадь. Выберите место на карте':'Перетаскивайте карту или выберите место из списка');
    const selected=gm&&mapArea===area ? drawing.querySelector('.target')?.dataset.pin : null;
    mapLayer=layer;
    mapArea=area;
    const atlas=activeMap();
    const cityGM=gm&&mapArea==='city';
    drawing.innerHTML=atlas.players+(fair?fairButtons(gm):'');
    if(cityGM) drawing.querySelector('svg').insertAdjacentHTML('beforeend',maps.sleighMark);
    byId('mapTitle').textContent=atlas.title;
    byId('mapAccess').hidden=!gm;
    byId('mapAccessText').textContent=locked
      ? 'Игрокам видна только ярмарка.'+(session.cityVisible===undefined?' Город откроется в начале третьей сцены.':'')
      : 'Игрокам доступны обе карты.';
    byId('toggleCity').textContent=locked?'Открыть город игрокам':'Скрыть город';
    byId('mapTime').hidden=!cityGM;
    if(cityGM) previewCaravan(slider.valueAsNumber);
    else {
      byId('caravanPlace').textContent='';
      byId('caravanClock').textContent='';
    }
    byId('roadMap').hidden=!cityGM;
    byId('roadMap').innerHTML=cityGM?travelCard():'';
    book.querySelectorAll('[data-atlas]').forEach(el=>{
      const active=el.dataset.atlas===area;
      el.classList.toggle('active',active);
      el.setAttribute('aria-pressed',String(active));
      el.disabled=!gm&&locked&&el.dataset.atlas==='city';
      el.title=el.disabled?'Город ещё не открыт':el.textContent;
    });
    book.querySelectorAll('[data-layer]').forEach(el=>{
      el.classList.toggle('active',el.dataset.layer===layer);
      el.setAttribute('aria-pressed',String(el.dataset.layer===layer));
    });
    byId('places').hidden=fair;
    byId('places').innerHTML=fair?'':atlas.places.map(p=>`<button data-place="${p.id}">${esc(p.name)}<small>${esc(gm&&p.gm?p.gm:p.info)}</small></button>`).join('');
    changeZoom(1,0,0);
    if(selected&&page==='map'&&!pendingPlace) focusPlace(selected);
  }
  function focusPlace(id){
    const p=activeMap().places.find(p=>p.id===id);
    if(!p) return;
    const x=p.xy[0]/1600,y=p.xy[1]/1131;
    if(mapArea==='city'&&maps.times[id]){
      const [h,m]=maps.times[id].split(':').map(Number);
      previewCaravan(h*60+m);
    }
    changeZoom(pan.clientWidth<650?3.5:2,x,y);
    if(mapArea==='fair'){
      pan.scrollIntoView({block:'center'});
      return;
    }
    drawing.querySelector('.target')?.remove();
    drawing.insertAdjacentHTML('beforeend',`<div class="target" data-pin="${p.id}" style="left:${x*100}%;top:${y*100}%"></div>`);
    byId('places').querySelector('[aria-current]')?.removeAttribute('aria-current');
    byId('places').querySelector('[data-place="'+id+'"]').setAttribute('aria-current','location');
    if(pan.getBoundingClientRect().top<0||pan.getBoundingClientRect().bottom>innerHeight) pan.scrollIntoView({block:'center'});
  }
  pan.onpointerdown=e=>{
    if(e.button!==0) return;
    if(!e.target.closest('button')) closeFair();
    if(e.pointerType==='touch'||zoom===1) return;
    drag={x:e.clientX,y:e.clientY,left:pan.scrollLeft,top:pan.scrollTop};
  };
  pan.onpointermove=e=>{
    if(!drag||!(e.buttons&1)) return;
    const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
    if(!pan.hasPointerCapture(e.pointerId)){
      if(Math.hypot(dx,dy)<5) return;
      pan.setPointerCapture(e.pointerId);
      pan.classList.add('drag');
      closeFair();
    }
    pan.scrollLeft=drag.left-dx;
    pan.scrollTop=drag.top-dy;
  };
  pan.onpointerup=pan.onpointercancel=pan.onlostpointercapture=()=>{drag=null;pan.classList.remove('drag')};
  pan.ondblclick=e=>{
    if(e.target.closest('button')) return;
    const rect=drawing.getBoundingClientRect();
    changeZoom(zoom>=4?1:zoom*2,(e.clientX-rect.left)/rect.width,(e.clientY-rect.top)/rect.height);
  };

  // В персональную копию попадают движок листа и данные только одного героя.
  function personalFile(){
    const hero=deepClone(getHeroById(state.selectedId));
    hero.gmNote='';
    hero.player='';
    const doc=new DOMParser().parseFromString(BASE_HTML_SNAPSHOT,'text/html');
    // Оставляем в файле игрока только его собственную историю.
    doc.querySelectorAll('#partyFyi,#fyiShow').forEach(el=>el.remove());
    doc.querySelectorAll('#namesFyi article').forEach(note=>{
      // Если история уже напечатана на листе, отдельная не нужна.
      if(note.id!==hero.id+'Note' || hero.fyi) note.remove();
    });
    if(hero.id!=='maximinus' || hero.fyi) doc.getElementById('fyiCode').remove();
    doc.querySelectorAll('#book,#bookData,#bookCode,#bookStyle,#personalFile,#packFromSheets,[data-role],#kbdBar').forEach(el=>el.remove());
    const slug=hero.id.replace(/[^a-z0-9_-]/gi,'')||'hero';
    doc.title=(hero.name||hero.archetype)+' · '+document.body.dataset.bookName;
    doc.body.dataset.personal=slug;
    doc.getElementById('heroes').hidden=false;
    doc.querySelector('.page-title').textContent='Личный лист';
    doc.querySelector('.eyebrow').textContent=document.body.dataset.bookName+' · Новый год';
    const style=doc.createElement('style');
    style.textContent='.gm-only,.status-pills,.party-dock-wrap,[data-view],.controls .seg{display:none!important}.topbar-inner{flex-wrap:nowrap}.controls{width:auto}';
    doc.head.append(style);
    const source=doc.getElementById('sheetsCode');
    let code=source.textContent;
    code=code.slice(0,code.indexOf(DATA_MARKER_START)+DATA_MARKER_START.length)+'\nconst DEFAULT_CHARACTERS = '+safeJsonForScript([hero])+';\n'+code.slice(code.indexOf(DATA_MARKER_END));
    source.textContent=code.replaceAll('pchk_guests_v2_','pchk_personal_'+slug+'_')
      .replace('let characters = loadInitialCharacters();','let characters = deepClone(NORMALIZED_DEFAULTS);')
      .replace('view: initialPrefs.view,','view: "stage",')
      .replace(/<button class="paper-btn" type="button" data-original[^\n]+/,'');
    triggerDownload(slug+'.html','<!DOCTYPE html>\n'+doc.documentElement.outerHTML,'text/html;charset=utf-8');
  }

  function sheet(i){
    state.view=i===undefined?'board':'stage';
    if(i!==undefined) state.selectedId=characters[i].id;
    state.filter='all';
    persistPrefs();
    if(location.hash==='#heroes') route(); else location.hash='heroes';
  }
  function themeIcon(){
    byId('light').innerHTML=state.theme==='winter'?ICONS.sun:ICONS.moon;
  }
  function route(){
    closeFair();
    if(mapPage.classList.contains('map-fit')) fitMap(false);
    const [dest,index,detail]=location.hash.slice(1).split('/');
    const groups=byId('characterNav');
    page=dest==='characters' ? (['residents','guests'].includes(index)?index:'heroes')
      : ['home','heroes','story','map','rules'].includes(dest)?dest:'home';
    const group=groups.querySelector(`[data-group="${page}"]`);
    groups.hidden=!group;
    for(const link of groups.querySelectorAll('a')){
      if(link===group) link.setAttribute('aria-current','page');
      else link.removeAttribute('aria-current');
    }
    if(contactViewer.open) contactViewer.close();
    if(popup.open) popup.close();
    if(fyiDialog.open) fyiDialog.close();
    if(portraitViewer.open) portraitViewer.close();
    if(state.drawerOpen) closeDrawer(true);
    if(state.exportOpen) closeExportMenu();
    if(page!=='heroes'&&!state.showGm) {
      state.showGm=true;
      renderTopbar();
    }
    byId('pages').hidden=page==='heroes';
    byId('heroes').hidden=page!=='heroes';
    for(const el of byId('pages').children) el.hidden=el.id!==page;
    for(const a of book.querySelectorAll('.chapters a')) {
      if(a.hash==='#'+(group?'characters':page)) a.setAttribute('aria-current','page');
      else a.removeAttribute('aria-current');
    }
    for(const section of book.querySelectorAll('.directory')){
      if(section.hidden) section.replaceChildren();
      else directory(page,group.textContent.trim());
    }
    if(page==='home') home();
    if(page==='story'){
      if(index && Number.isInteger(+index) && +index>0) shown=Math.min(+index-1,fightAt);
      story();
      if(shown===fightAt&&['guests','sleigh'].includes(detail)) showModal(detail);
    }
    if(page==='map'){
      const area=pendingArea||(['fair','city'].includes(index)?index:cityVisible()?'city':'fair');
      showMap('players',area);
      if(pendingPlace) focusPlace(pendingPlace);
      pendingPlace=pendingArea=null;
    }
    if(page==='heroes' || document.body.classList.contains('view-fyi')) renderAll();
    themeIcon();
    window.scrollTo(0,0);
  }
  window.addEventListener('hashchange',route);
  byId('begin').onclick=()=>{ if(session.won) return showModal('finish'); running(true);openScene(session.scene); };
  byId('allHeroes').onclick=()=>sheet();
  byId('sceneSelect').onchange=e=>openScene(+e.target.value);
  byId('light').onclick=()=>byId('themeBtn').click();
  byId('dismiss').onclick=()=>popup.close();
  popup.onclick=e=>{
    const r=popup.getBoundingClientRect();
    if(e.target===popup&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)) popup.close();
  };
  byId('mapDownload').onclick=()=>triggerDownload(mapArea==='fair'?'fair-players.svg':'chernomorozye-players.svg',activeMap().players,'image/svg+xml;charset=utf-8');
  byId('toggleCity').onclick=()=>{
    session.cityVisible=!cityVisible();
    save();
    showMap('players',session.cityVisible?'city':'fair');
  };
  byId('personalFile').onclick=()=>{closeExportMenu();personalFile()};
  byId('packFromSheets').onclick=()=>{closeExportMenu();showModal('pack')};
  byId('heroes').addEventListener('click',e=>{
    if(!e.target.closest('[data-original]')||!state.showGm) return;
    const n=getHeroIndex(state.selectedId);
    const card=normalizeCharacter({portrait:DEFAULT_CHARACTERS[n].portrait,...originals[n]},n);
    modal('Исходный лист · '+(card.player||card.name),renderSheetHtml(card,n,{forPrintAll:true}));
    body.querySelectorAll('button').forEach(btn=>btn.disabled=true);
  });
  new MutationObserver(themeIcon).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
  book.addEventListener('input',e=>{
    if(e.target.matches('.notes')){
      session.notes=e.target.value; save();
      if(memoryOnly) byId('saveStatus').textContent='Только до закрытия вкладки';
    }
    if(e.target.hasAttribute('data-flag')){
      session.flags[+e.target.dataset.flag]=e.target.checked; save(); evidence();
    }
  });
  book.addEventListener('change',e=>{
    const d=e.target.dataset;
    if('healer' in d){
      session.healerUsed=e.target.checked;
      save();
    }
    if('origin' in d){session.origin=e.target.value;delete session.arrivalMode;changePlan()}
    if('spoke' in d){
      session.spoken[shown]??={};
      session.spoken[shown][d.spoke]=e.target.checked;
      save();
      book.querySelectorAll('[data-spoken-count]').forEach(el=>el.textContent=spokenCount());
    }
    if('condition' in d){
      session.condition[d.condition]=+e.target.value;
      save();updateEnemies();
    }
    if('departure' in d){session.departure=+e.target.value;changePlan()}
    if('transport' in d){
      session.onFoot=e.target.value==='walk';
      session.onBayun=e.target.value==='bayun';
      changePlan();
    }
    if('size' in d||'extra' in d){
      const inPopup=popup.contains(e.target);
      const field='size' in d?'size':'extra';
      session[field]=field==='size'?+e.target.value:e.target.value;
      if(!lineups[session.size].includes(session.extra)) session.extra=lineups[session.size][0];
      if(!hasHero('bayun')) session.onBayun=false;
      save();
      if(inPopup && e.target.closest('.pack')) body.innerHTML=packModal();
      else if(inPopup) e.target.closest('.party-picker').outerHTML=partyPicker();
      if(page==='home') home();
      if(page==='story') story();
      (inPopup?body:byId('fight')).querySelector('[data-'+field+']')?.focus({preventScroll:true});
    }
  });
  book.addEventListener('click',e=>{
    const el=e.target.closest('button,a');
    if(!el||el.disabled) return;
    const d=el.dataset;
    if('contactArt' in d){
      const source=el.querySelector('img,.face');
      contactViewer.prepend(source.cloneNode(true));
      contactViewer.setAttribute('aria-label',source.alt||source.getAttribute('aria-label'));
      byId('sysToast').classList.remove('visible');
      contactViewer.showModal();
      return;
    }
    if('arrival' in d){
      session.arrivalMode=d.arrival;
      changePlan();
      byId('scene').querySelector('[data-arrival][aria-pressed="true"]').focus({preventScroll:true});
    }
    if('chase' in d){
      delete session.arrivalMode;
      session.chase=session.chase===d.chase?'':d.chase;
      session.origin=scenes[shown].chase[session.chase]?.pin||'fair';
      session.flags[2]=session.chase==='fair';
      changePlan();
      byId('scene').querySelector('[data-chase="'+d.chase+'"]').focus({preventScroll:true});
    }
    if('first' in d){
      session.firstStall=session.firstStall===d.first?'':d.first;
      save();
      if(page==='story') story();
      if(page==='map'){
        const place=fairPlaces.find(p=>p.id===d.first);
        fairCard.innerHTML=fairContent(place);
        fairCard.querySelector('[data-first]')?.focus({preventScroll:true});
      }
    }
    if('stop' in d){
      delete session.arrivalMode;
      session.venue=session.venue===d.stop?'':d.stop;
      changePlan();
      if(page==='map') { if(session.venue) focusPlace(session.venue); else changeZoom(1,0,0) }
    }
    if(el.hash&&el.hash===location.hash){e.preventDefault();route();return}
    if('modal' in d) showModal(d.modal);
    if('rollHead' in d) drawHead(1+Math.floor(Math.random()*heads.length));
    if('head' in d) drawHead(+d.head);
    if('clue' in d) showClue(+d.clue);
    if('heroSheet' in d) sheet(+d.heroSheet);
    if('board' in d) sheet();
    if('print' in d) window.print();
    if(el.id==='printOne') { popup.close(); printPack([['masters',['story']]],shown) }
    if(el.id==='printBook') { popup.close(); printPack([['masters',['story']]]) }
    if('printPack' in d){
      const parts=[...body.querySelectorAll(d.printPack==='all'?'[data-pack]':`[data-pack="${d.printPack}"]`)]
        .map(box=>[box.dataset.pack,[...box.querySelectorAll('input:checked')].map(i=>i.value)]).filter(([,keys])=>keys.length);
      if(!parts.length) return showSysToast('Отметьте, что печатать.');
      popup.close(); printPack(parts);
    }
    if('scene' in d) openScene(+d.scene);
    if('live' in d) setScene(+d.live);
    if(el.id==='mapFit'){
      closeFair();
      fitMap(!mapPage.classList.contains('map-fit'));
    }
    if('fair' in d) selectFair(el,e.detail===0);
    if('fairClose' in d) closeFair(true);
    if('near' in d){closeFair(true);focusPlace(d.near)}
    if('layer' in d) showMap(d.layer);
    if('atlas' in d) showMap(mapLayer,d.atlas);
    if('place' in d) {
      if(page==='map') focusPlace(d.place);
      else { pendingArea=d.area;pendingPlace=pendingArea==='fair'?null:d.place;location.hash='map' }
    }
    if('zoom' in d){closeFair();changeZoom(+d.zoom===0?1:zoom*2**Number(d.zoom))}
    if('shootingPrize' in d&&!session.shootingPrize) {
      session.shootingPrize=true;
      session.coins++;
      book.querySelectorAll('[data-shooting-prize]').forEach(button=>{
        button.disabled=true;
        button.textContent='Приз выдан';
      });
      updateDesk();
      showSysToast('За трёх уток +1. В общем котле теперь '+session.coins+'.');
    }
    if('clock' in d) running(!session.tick);
    if('dice' in d) {
      const n=+d.dice;
      session.rolls.unshift([n,1+Math.floor(Math.random()*n)]);
      session.rolls.length=Math.min(6,session.rolls.length);
      updateDesk();
    }
    if('count' in d){
      const n=d.count,k=Number(d.delta);
      const contact=contacts.find(s=>s.npc.id===n);
      if(n==='coins'){ session.coins=Math.max(0,session.coins+k);updateDesk() }
      else if(contact){
        session.injuries[n]=Math.min(contact.npc.hp,Math.max(0,(session.injuries[n]||0)-k));
        save();updateContacts();
      } else {
        if(n==='round') session.round=Math.max(1,session.round+k);
        else session.injuries[n]=Math.min(enemyData()[n][1],Math.max(0,(session.injuries[n]||0)-k));
        save(); updateEnemies();
      }
    }
    if(el.id==='saveNotes') notesFile();
    if(el.id==='saveGame') {popup.close();downloadUpdatedHtml()}
    if(el.id==='resetGame'){
      session=fresh();shown=0;
      runtime={currentHp:{},usedAbilities:{}};
      persistRuntime();
      updateDesk();
      popup.close();
      if(location.hash==='#home') route(); else location.hash='home';
    }
  });
  route();
});
