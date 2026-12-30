const { ipcRenderer: ipc } = require("electron");
if (
  process.isMainFrame &&
  (location.origin === "https://claude.ai" || location.protocol === "file:")
)
  window.addEventListener("DOMContentLoaded", boot, { once: true });
async function boot() {
  const { cfg, test, assets, dialogue, mac } = await ipc.invoke("init");
  if (mac) cfg.source = 0;
  function deck(lines,classic=false){
    let stack=[],last;
    return ()=>{
      if(!stack.length){
        stack=[...new Set(lines)]
        for(let i=stack.length-1;i>0;i--){
          const j=Math.floor(Math.random()*(i+1));
          [stack[i],stack[j]]=[stack[j],stack[i]]
        }
        if(classic&&!last)stack.push(...stack.splice(stack.indexOf(lines[0]),1))
        else if(stack.length>1&&stack.at(-1)===last)stack.unshift(stack.pop())
      }
      return last=stack.pop()
    }
  }
  const normalLine=deck(dialogue.regular),comboLine=deck(dialogue.combo,true)
  cfg.fontPx=cfg.fontPx||16;
  const sample="让我先把问题理清楚，再陪你拆成小步骤。"
  const measure=document.createElement('canvas').getContext('2d')
  function wrap(text,size,width){
    measure.font='bold '+size+'px system-ui,sans-serif'
    const len=s=>measure.measureText(s).width
    return text.split(/\n/).flatMap(s=>{
      if(len(s)<=width)return [s]
      const units=[]
      for(const u of s.match(/[a-zA-Z0-9]+(?:[’'./_-][a-zA-Z0-9]+)*%?|\s+|./gu)||[]){
        if(units.length&&(/^[，。？！、；：,.!?%）”’》」\s]/u.test(u)||/[（《「“]$/u.test(units.at(-1)))&&len(units.at(-1)+u)<=width)units[units.length-1]+=u
        else if(len(u)>width)units.push(...u)
        else units.push(u)
      }
      let result=[],cost=Array(units.length+1).fill(Infinity),next=[]
      cost[units.length]=0
      for(let i=units.length-1;i>=0;i--){
        let part=''
        for(let j=i;j<units.length;j++){
          part+=units[j];const t=part.trim(),w=len(t)
          if(w>width&&j>i)break
          const v=cost[j+1]+1+(1-w/width)**2+(t.replace(/[，。！？,.!?]/gu,'').length<2?2:0)-(/[，。！？；、,.!?;]$/u.test(t)?.18:0)
          if(v<cost[i]){cost[i]=v;next[i]=j+1}
        }
      }
      for(let i=0;i<units.length;i=next[i])result.push(units.slice(i,next[i]).join('').trim())
      return result
    })
  }
  const mount = document.createElement("claude-desk-hud");
  document.body.append(mount);
  const root = mount.attachShadow({ mode: "closed" });
  const style = new CSSStyleSheet();
  style.replaceSync(`
 :host{all:initial} *{box-sizing:border-box;font:13px/1.45 system-ui,sans-serif;color:#984225}
 button,select,input{cursor:pointer;accent-color:#d6653c}
 button,select{border:1px solid #ebdacf;background:#fffaf6;border-radius:9px;padding:7px 11px}
 button:hover{background:#ffe6d4} button.main{background:#c6532a;color:white;border:0}
 #pet,#strip,#bubble,#card,.star{position:fixed;z-index:2147483600}
 #pet{filter:drop-shadow(0 3px 5px #45261a2d);touch-action:none;user-select:none;cursor:grab;transform-origin:50% 100%;animation:breath 3.2s ease-in-out infinite}
 @keyframes breath{50%{transform:scaleY(.978)}}
 #strip{padding:0 8px;height:20px;font-size:12px;white-space:nowrap;text-overflow:ellipsis;overflow:hidden;background:#fff9f2ed;border:0}
 #bubble{background:#fffdfa;border:3px solid #d97757;border-radius:50%;width:320px;text-align:center;padding:25px 47px;filter:drop-shadow(0 3px 5px #45261a29);cursor:pointer}
 #bubble:after,#bubble:before{content:'';position:absolute;background:white;right:23%;bottom:-15px;width:15px;height:9px;border:2px solid #d97757;border-radius:50%}
 #bubble:before{right:18%;bottom:-25px;width:8px;height:6px}
 #card{width:min(412px,94vw);max-height:86vh;overflow:auto;border:1px solid #efd3bf;background:#fffaf6;border-radius:18px;box-shadow:0 14px 55px #49210b38;padding:18px}
 #card header{position:sticky;top:-18px;background:#fffaf6;padding:10px 0;z-index:2}
 #card.wide{width:min(704px,94vw);max-height:min(584px,84vh);left:50%;top:50%;transform:translate(-50%,-50%)}
 header,.row,footer{display:flex;align-items:center;justify-content:space-between;gap:7px;flex-wrap:wrap}
 header{border-bottom:1px solid #edd9cb;padding-bottom:9px} h2,b{font-weight:650;color:#bd512b;margin:0}h2{font-size:18px}
 section{margin:13px 0}small{font-size:12px;color:#90533b;display:block;margin:6px 0}
 strong{display:block;color:#cf5c2a;font-weight:700;font-size:18px}
 .tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(132px,1fr));gap:8px;margin:8px 0}
 .tile{background:#f7eae1;border-radius:10px;padding:10px;overflow-wrap:anywhere}
 .track{margin:6px 0 11px;height:7px;background:#efe2d9;border-radius:6px;overflow:hidden}
 .track i{display:block;height:100%;background:#d97147;border-radius:6px}
 .star{pointer-events:none;font-size:19px;text-shadow:0 1px white;color:#e77436}
 [hidden]{display:none!important}
 `);
  root.adoptedStyleSheets = [style];
  function el(parent, tag, text, cls) {
    let n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    parent.append(n);
    return n;
  }
  function button(parent, name, fn, cls) {
    let n = el(parent, "button", name, cls);
    n.onclick = (e) => {
      if (e.isTrusted || test) fn();
    };
    return n;
  }
  const pet = el(root, "canvas"),
    strip = el(root, "button"),
    bubble = el(root, "div"),
    card = el(root, "div");
  pet.id = "pet";
  strip.id = "strip";
  bubble.id = "bubble";
  card.id = "card";
  pet.width = pet.height = 512;
  pet.title = "单击查额度 · 右键快览 · 拖动贴边";
  strip.hidden = bubble.hidden = card.hidden = true;
  const pic = await createImageBitmap(
    new Blob([assets[0]], { type: "image/png" }),
  );
  const ctx = pet.getContext("2d");
  let snd,
    clips,
    voice,
    stage = 0,
    combo = 0,
    last = 0,
    pointer,
    frame = 0,
    until = 0,
    auto,
    view = "",
    selected = 0;
  let data = { q: ["Claude", 0, [], "正在读取"], rows: [], days: {} };
  const num = (n) =>
    n >= 1e6
      ? (n / 1e6).toFixed(2) + "M"
      : n >= 1e3
        ? (n / 1000).toFixed(1) + "k"
        : String(n);
  const date = (t) =>
    t ? new Date(t * 1000).toLocaleString("zh-CN") : "暂无采样";
  const clamp = (v, a, b) => Math.max(a, Math.min(v, b));
  function sound(i) {
    if (!snd) {
      snd = new AudioContext();
      clips = assets.slice(1).map((arr) => {
        const pcm = new Int16Array(new Uint8Array(arr).slice(44).buffer),
          b = snd.createBuffer(1, pcm.length, 44100);
        b.copyToChannel(
          Float32Array.from(pcm, (v) => v / 32768),
          0,
        );
        return b;
      });
    }
    if (snd.state === "suspended") snd.resume();
    voice?.stop();
    voice = snd.createBufferSource();
    voice.buffer = clips[i];
    const gain = snd.createGain();
    gain.gain.value = cfg.volume;
    voice.connect(gain).connect(snd.destination);
    voice.start();
  }
  function show(i, ms = 0) {
    frame = i;
    ctx.clearRect(0, 0, 512, 512);
    ctx.drawImage(
      pic,
      (i % 3) * 512,
      Math.floor(i / 3) * 512,
      512,
      512,
      0,
      0,
      512,
      512,
    );
    until = Date.now() + ms;
  }
  function pos(n, x, y) {
    n.style.left = clamp(x, 0, innerWidth - n.offsetWidth) + "px";
    n.style.top = clamp(y, 0, innerHeight - n.offsetHeight) + "px";
  }
  function dock() {
    let { edge: e, f, size: w } = cfg;
    pet.style.width = pet.style.height = w + "px";
    pos(
      pet,
      (innerWidth - w) * (e === "left" ? 0 : e === "right" ? 1 : f),
      (innerHeight - w) * (e === "top" ? 0 : e === "bottom" ? 1 : f),
    );
    place();
  }
  function place() {
    const x = pet.offsetLeft,
      y = pet.offsetTop;
    if (!bubble.hidden)
      pos(
        bubble,
        x + cfg.size / 2 - bubble.offsetWidth/2,
        y > bubble.offsetHeight + 30
          ? y - bubble.offsetHeight - 30
          : y + cfg.size + 6,
      );
    if (view === "quick")
      pos(
        card,
        x > innerWidth / 2 ? x - card.offsetWidth - 10 : x + cfg.size + 10,
        y + cfg.size - card.offsetHeight,
      );
  }
  // The strip is a sibling of the composer. It never inherits the avatar transform.
  let composer,
    observer = new ResizeObserver(anchor);
  function anchor() {
    if (!composer?.isConnected) {
      strip.hidden = true;
      return;
    }
    const r = composer.getBoundingClientRect();
    if (
      r.bottom > innerHeight - 23 &&
      r.bottom <= innerHeight + 1 &&
      !composer.hasAttribute("data-desk-gap")
    ) {
      composer.setAttribute("data-desk-gap", "1");
      composer.style.marginBottom =
        parseFloat(getComputedStyle(composer).marginBottom) + 26 + "px";
      requestAnimationFrame(anchor);
    }
    strip.hidden = r.width < 100 || r.bottom < 0 || r.top > innerHeight;
    strip.style.maxWidth = Math.min(innerWidth - 12, r.width) + "px";
    pos(strip, r.left + (r.width - strip.offsetWidth) / 2, r.bottom + 3);
  }
  function locate() {
    const editor = [
      ...document.querySelectorAll(
        "main [contenteditable=true], [contenteditable=true].ProseMirror, [role=textbox][contenteditable=true],main textarea",
      ),
    ]
      .filter((x) => x.getBoundingClientRect().width > 120)
      .pop();
    let next = editor?.closest('form,[data-testid="chat-input-container"]');
    if (next && next.offsetHeight > innerHeight * 0.72) next = null;
    if (!next && editor) {
      next = editor.parentElement;
      for (
        let n = next;
        n && n !== document.body && n.offsetHeight < innerHeight * 0.75;
        n = n.parentElement
      )
        if (n.querySelector("button")) {
          next = n;
          break;
        }
    }
    if (next !== composer) {
      observer.disconnect();
      composer = next;
      if (composer) observer.observe(composer);
    }
    anchor();
  }
  let pending = false;
  const schedule = () => {
    if (!pending) {
      pending = true;
      setTimeout(() => {
        pending = false;
        locate();
      }, 32);
    }
  };
  new MutationObserver(schedule).observe(document.body, {
    childList: true,
    subtree: true,
  });
  window.addEventListener("resize", () => {
    dock();
    schedule();
  });
  document.addEventListener("scroll", schedule, true);
  function update() {
    const r = data.rows[0];
    if (r) {
      const [a, b, c, d] = r.total;
      strip.textContent =
        "Claude Code 最近会话  ·  " +
        r.turns +
        " 轮  ·  " +
        num(a + b + c + d) +
        " Token  ·  缓存 " +
        Math.round((100 * c) / Math.max(1, a + b + c)) +
        "%  ·  上下文 " +
        num(r.context);
    } else strip.textContent = "Claude 娘  ·  查看额度与上下文";
    locate();
    if (view) panel(view);
  }
  let busy = false;
  async function read(refresh = false) {
    if (busy) return;
    busy = true;
    try {
      const result = await ipc.invoke("data", refresh);
      if (result?.rows) {
        let old = data.rows[0],
          r = result.rows[0];
        data = result;
        if (
          old &&
          r &&
          r.time > old.time &&
          r.state === "idle" &&
          r.count !== old.count
        ) {
          show(4, 2400);
          say("这一轮记录了 " + num(r.current) + " Token", 10000);
        }
      } else data.q = ["Claude", 0, [], result?.error || "暂无数据"];
      update();
    } finally {
      busy = false;
    }
  }
  function line(parent, title, value) {
    let l = el(parent, "div", null, "row");
    el(l, "b", title);
    el(l, "span", value);
  }
  function bar(parent, title, v, detail = "") {
    line(parent, title, detail + "  " + Number(v.toFixed(1)) + "%");
    const fill=el(el(parent,"div",null,"track"),"i");
    fill.style.width=clamp(v,0,100)+"%";
    if(title.includes("剩余")&&v>15)fill.style.background="#179d7e";
  }
  function meter(parent,r) {
    if(!r)return
    const limit=r.cap||1000000;
    bar(parent,'上下文已用',100*r.context/limit,num(r.context)+' / '+num(limit)+(r.cap?'':' 参考'))
  }
  function tiles(parent, values) {
    let group = el(parent, "div", null, "tiles");
    for (const [k, v] of values) {
      let t = el(group, "div", k, "tile");
      el(t, "strong", v);
    }
  }
  function options(parent, items, i, fn) {
    let s = el(parent, "select");
    items.forEach((x) => el(s, "option", x));
    s.selectedIndex = i;
    s.onchange = () => fn(s.selectedIndex);
  }
  function panel(name) {
    view = name;
    card.replaceChildren();
    card.hidden = !view;
    if (!view) return;
    hide();
    card.className = name === "quick" ? "" : "wide";
    card.removeAttribute("style");
    let h = el(card, "header");
    el(
      h,
      "h2",
      "✦  " +
        {
          quick: "Claude 娘",
          detail: "Claude 上下文观察窗",
          days: "每日统计",
          settings: "挂件设置",
        }[name],
    );
    if (name === "detail" && data.rows.length)
      options(
        h,
        data.rows.map((r) => date(r.time) + " · " + r.model),
        selected,
        (i) => {
          selected = i;
          panel(name);
        },
      );
    button(h, "关闭 ×", () => panel(""));
    const r = data.rows[name === "detail" ? selected : 0] || data.rows[0];
    if (name === "settings") {
      const preview=el(card,"div",null,"tile")
      const render=()=>{preview.textContent=cfg.fontPx+" px   ·   "+wrap(sample,cfg.fontPx,Math.max(204,cfg.fontPx*19-116)).join("\n");Object.assign(preview.style,{fontSize:cfg.fontPx+"px",whiteSpace:"pre-line",textAlign:"center"})}
      render()
      for (const [key, title, min, max, step] of [
        ["fontPx", "台词字号", 11, 24, 1],
        ["size", "头像大小", 72, 210, 1],
        ["volume", "点击音量", 0, 1, 0.01],
      ]) {
        let item = el(card, "section", title + "   "),
          s = el(item, "input");
        Object.assign(s, { type: "range", min, max, step, value: cfg[key] });
        s.oninput = () => {
          cfg[key] = +s.value;render();
          dock();
        };
        s.onchange = () => ipc.invoke("save", cfg);
      }
    } else if (name === "days") {
      for (let i = 0; i < 30; i++) {
        let d = new Date();
        d.setDate(d.getDate() - i);
        const key = d.toLocaleDateString("sv-SE");
        line(
          card,
          key,
          num((data.days[key] || []).reduce((a, b) => a + b, 0)) + " Token",
        );
      }
    } else {
      if (r) {
        const [a, b, c, d] = r.total;
        let section = el(card, "section");
        meter(section,r);
        el(section, "small", "Claude Code · " + r.model + " · " + date(r.time));
        tiles(section, [
          ["累计 Token", num(a + b + c + d)],
          ["缓存命中率", ((100 * c) / Math.max(1, a + b + c)).toFixed(1) + "%"],
          ...(name === "detail"
            ? [
                ["轮次 / 请求", r.turns + " / " + r.count],
                ["生成速度", r.speed ? r.speed + " tok/s" : "未采样"],
              ]
            : []),
        ]);
        el(
          section,
          "small",
          "新输入 " +
            num(a) +
            " · 写缓存 " +
            num(b) +
            " · 读缓存 " +
            num(c) +
            " · 输出 " +
            num(d),
        );
        if (name === "detail") {
          const comp = r.composition,
            total = Object.values(comp).reduce((a, b) => a + b, 0);
          el(section, "b", "可见记录构成 · 按字符估算");
          for (let k of ["系统事件", "工具", "对话"])
            bar(section, k, ((comp[k] || 0) * 100) / Math.max(1, total));
        }
      } else
        el(card, "small", "尚无 Claude Code 记录。网页聊天不提供逐轮 Token。");
      let s = el(card, "section"),
        [title, ts, items, note] = data.q;
      line(s, "模型剩余额度", title);
      el(s, "small", note || date(ts));
      for (const [n, v, t] of items) {
        if (t && t < Date.now() / 1000) line(s, n, "已到重置时间 · 请刷新");
        else bar(s, n+"剩余", v, t ? "重置 " + date(t) : "");
      }
      options(
        s,
        mac ? ["Claude Code 状态栏"] : ["桌面账号", "Cage CLI", "Claude Code 状态栏"],
        cfg.source,
        async (i) => {
          if (busy) return;
          cfg.source = i;
          await ipc.invoke("save", cfg);
          read();
        },
      );
      if (name === "detail" && r) {
        el(
          s,
          "small",
          "活跃工具  " + r.tools.map(([k, v]) => k + " ×" + v).join("   "),
        );
        el(s, "b", "最重请求 · Top 5");
        for (const [n, t] of r.steps) line(s, date(t), num(n) + " Token");
      }
    }
    const foot = el(card, "footer");
    button(
      foot,
      name === "quick" ? "上下文观察窗" : "返回快览",
      () => panel(name === "quick" ? "detail" : "quick"),
      "main",
    );
    button(foot, "每日统计", () => panel("days"));
    button(foot, "刷新", () => read(true));
    button(foot, "设置", () => panel("settings"));
    place();
  }
  function hide() {
    clearTimeout(auto);
    bubble.hidden = true;
    stage = 0;
  }
  let pages=[],pageIndex=0
  function page(){
    bubble.replaceChildren()
    const note=el(bubble,"b",pages[pageIndex].join("\n"))
    Object.assign(note.style,{whiteSpace:"pre",display:"block",fontSize:cfg.fontPx+"px",lineHeight:"1.45"})
    if(pages.length>1)el(bubble,"small",(pageIndex+1)+" / "+pages.length+" · 点击翻页")
    place()
  }
  function say(text, ms = 8000) {
    bubble.replaceChildren();
    pages=[];pageIndex=0
    const width=Math.min(innerWidth-20,Math.max(320,cfg.fontPx*19))
    bubble.style.width=width+"px"
    if(text){
      const rows=wrap(text,cfg.fontPx,width-116)
      for(let i=0;i<rows.length;i+=4)pages.push(rows.slice(i,i+4))
      page()
    }
    bubble.hidden = false;
    place();
    clearTimeout(auto);
    auto = setTimeout(hide, ms);
  }
  function poke(e) {
    combo = Date.now() - last < 1600 ? combo + 1 : 1;
    last = Date.now();
    const triple = combo === 3;
    show(triple ? 4 : 3, triple ? 1800 : 400);
    pet.animate(
      [
        { transform: "scale(1.04,.94) rotate(-2deg)" },
        { offset: 0.45, transform: "scale(.97,1.04) rotate(2deg)" },
        { transform: "none" },
      ],
      { duration: 380, easing: "ease-out" },
    );
    for (let g of triple ? "♥✦★♪♥✦" : "♥✦★") {
      let star = el(root, "span", g, "star");
      star.style.pointerEvents = "none";
      pos(
        star,
        e.clientX + Math.random() * 44 - 22,
        e.clientY - 22 + Math.random() * 18,
      );
      star.animate(
        [
          { opacity: 0, transform: "scale(.6)" },
          {
            opacity: 1,
            offset: 0.2,
            transform: "translateY(-10px) scale(1.12)",
          },
          { opacity: 0, transform: "translateY(-48px) scale(.88)" },
        ],
        { duration: 920, easing: "cubic-bezier(.22,1,.36,1)" },
      ).onfinish = () => star.remove();
    }
    if (triple) {
      combo = 0;
      stage = 2;
      say(comboLine(), 4000);
    } else cycle();
  }
  function cycle() {
    if (stage === 2) return hide();
    if (stage++ === 0) {
      let [, ts, items, note] = data.q;
      say("")
      for(const [n,v,t] of items.slice(0,2)){
        if(t&&t<Date.now()/1000)line(bubble,n,'待刷新')
        else bar(bubble,n+'剩余',v)
      }
      meter(bubble,data.rows[0])
      if(note)el(bubble,'small',note)
      place();
    } else say(normalLine());
  }
  bubble.onclick=()=>{if(pageIndex+1<pages.length){pageIndex++;page()}else cycle()};
  bubble.onmouseenter = () => clearTimeout(auto);
  bubble.onmouseleave = () => (auto = setTimeout(hide, 8000));
  strip.onclick=()=>panel(view==="detail"?"":"detail");
  window.addEventListener("keydown",e=>{if(e.key==="Escape"&&view){e.stopPropagation();panel("")}},true);
  pet.oncontextmenu = (e) => {
    e.preventDefault();
    panel(view === "quick" ? "" : "quick");
  };
  pet.onpointerdown = (e) => {
    if (e.button !== 0) return;
    panel("");
    pet.setPointerCapture(e.pointerId);
    pointer = [e.clientX, e.clientY, pet.offsetLeft, pet.offsetTop, false];
    show(3, 400);
    sound(0);
  };
  pet.onpointermove = (e) => {
    if (!pointer) return;
    let [x, y, l, t] = pointer;
    if (Math.hypot(e.clientX - x, e.clientY - y) > 5) pointer[4] = true;
    if (pointer[4]) {
      hide();
      pos(pet, l + e.clientX - x, t + e.clientY - y);
    }
  };
  pet.onpointerup = (e) => {
    if (!pointer) return;
    sound(1);
    let drag = pointer[4];
    pointer = null;
    if (!drag) return poke(e);
    const x = pet.offsetLeft,
      y = pet.offsetTop,
      w = innerWidth - cfg.size,
      h = innerHeight - cfg.size;
    const [, edge, f] = [
      [x, "left", y / h],
      [w - x, "right", y / h],
      [y, "top", x / w],
      [h - y, "bottom", x / w],
    ].sort((a, b) => a[0] - b[0])[0];
    Object.assign(cfg, { edge, f });
    dock();
    pet.animate(
      [
        {
          transform:
            "translate(" +
            (x - pet.offsetLeft) +
            "px," +
            (y - pet.offsetTop) +
            "px)",
        },
        { transform: "none" },
      ],
      { duration: 190, easing: "ease-out" },
    );
    ipc.invoke("save", cfg);
  };
  pet.onpointercancel = () => {
    pointer = null;
    dock();
  };
  show(0);
  dock();
  update();
  setInterval(() => {
    if (Date.now() < until || pointer) return;
    let next =
      data.event === "wait"
        ? 2
        : document.querySelector(
              'button[data-testid="stop-button"],button[aria-label="Stop response"]',
            ) || data.event === "busy"
          ? 1
          : 0;
    if (frame !== next) show(next);
  }, 400);
  await read();
  if (test) {
    const check = () =>
      Math.abs(
        strip.getBoundingClientRect().top -
          composer.getBoundingClientRect().bottom -
          3,
      ) < 1;
    const wait = async (fn) => {
      for (let i = 0; i < 50; i++) {
        await new Promise((r) => setTimeout(r, 40));
        if (fn()) return true;
      }
      return false;
    };
    const start = await wait(check),
      before = strip.offsetTop;
    cfg.edge = "left";
    cfg.f = 0.5;
    dock();
    let fixed = strip.offsetTop === before;
    composer.style.height = "210px";
    await new Promise((r) => setTimeout(r, 150));
    const resized = await wait(() => check() && strip.offsetTop !== before);
    const old = composer;
    old.replaceWith(old.cloneNode(true));
    await new Promise((r) => setTimeout(r, 150));
    const remount = await wait(() => composer !== old && check());
    panel("detail");
    const details = card.textContent.includes("模型剩余额度")&&wrap(sample,16,204).join("|")==="让我先把问题理清楚，|再陪你拆成小步骤。";
    panel("settings");panel("");say(sample);
    panel("");
    await new Promise((r) => setTimeout(r, 400));
    await ipc.invoke("results", {
      start,
      fixed,
      resized,
      remount,
      details,
      sessions: data.rows.length,
      pass: start && fixed && resized && remount && details && !data.error,
    });
  } else setInterval(() => read(), 6000);
}
