(() => {
  // Always start the story at the top, so a reload never lands mid-chapter.
  if ('scrollRestoration' in history) history.scrollRestoration='manual';
  if (!location.hash) scrollTo(0,0);
  const stage=get('stage'), story=get('story');
  const canvas=get('space'), ctx=canvas.getContext('2d');
  const lens=new ParticleLens();
  const frames=[...stage.querySelectorAll('.frame')];
  const agents=[...stage.querySelectorAll('.agent')];
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const narrow=matchMedia('(max-width:760px) and (orientation:portrait), (max-width:690px) and (min-height:510px)');
  const rand=randomStream(1000);
  const dust=Array.from({length:2200},()=>[rand(),rand(),rand(),rand()]);
  const colors=['255,196,32','108,222,156','255,142,40','255,104,92'];
  const bloom=document.createElement('canvas');
  bloom.width=bloom.height=128;
  const low=bloom.getContext('2d');

  let width,height,ratio,travel,anchors;
  let position=0,clock=0,rotation=0,tilt=0,active=0;
  let orbitX=0,orbitY=0,drag=0,spin=0,pointer=null;
  let running=false,auto=false,muted=true;
  let start=performance.now(),last=start,frameId;
  const stamp=()=>performance.now()/1000;
  const view = () => clamp(-story.getBoundingClientRect().top/travel)*6.36;
  const place = n => window.scrollTo(0,scrollY+story.getBoundingClientRect().top+travel*n/6.36);

  // The DOM is the camera rig. A responsive layout change moves the 3D
  // anchors as well as their labels, without a separate mobile animation.
  function resize() {
    const bounds=stage.getBoundingClientRect();
    width=bounds.width;
    height=bounds.height;
    ratio=Math.min(devicePixelRatio,2,Math.sqrt(2900000/(width*height)));
    canvas.width=width*ratio;
    canvas.height=height*ratio;
    ctx.setTransform(ratio,0,0,ratio,0,0);
    travel=Math.max(1,story.offsetHeight-height);
    anchors={};
    for (const el of stage.querySelectorAll('.orb,.seed')) {
      const rect=el.getBoundingClientRect();
      anchors[el.id]={x:rect.x-bounds.x+rect.width/2,y:rect.y-bounds.y+rect.height/2,r:rect.width*.5};
    }
    position=view();
  }

  function glow(x,y,r,rgb,strength) {
    const g=ctx.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,'rgba('+rgb+','+strength+')');
    g.addColorStop(.44,'rgba('+rgb+','+strength*.31+')');
    g.addColorStop(1,'rgba('+rgb+',0)');
    ctx.fillStyle=g;
    ctx.fillRect(x-r,y-r,2*r,2*r);
  }
  function atmosphere(p) {
    ctx.globalCompositeOperation='source-over';
    ctx.globalAlpha=1;
    ctx.clearRect(0,0,width,height);
    const x=width*(.5+.17*Math.sin(p*1.32));
    const y=height*(.42+.05*Math.cos(p*2));
    glow(x,y,Math.max(width,height)*.65,'58,40,4',.3);
    ctx.globalCompositeOperation='lighter';
    // A sparse volume of motes, with a longer parallax arc near the lens.
    const spore=['#ffd020','#ffd020','#ffe9a0','#87e5a9'];
    for (const [u,v,z,j] of dust) {
      ctx.fillStyle=spore[(j*97|0)%4];
      const size=(.7+1.5*z*z)*Math.min(1,width/850+.32);
      const px=(u*width+width+(rotation*35+Math.sin(p*2+j*5)*63+Math.sin(clock*.45+j*40)*18)*z)%width;
      const py=(v*height+height*4+(clock*(9+16*j)+180*p)*z)%height;
      ctx.globalAlpha=(.07+.5*j**3)*(.68+.32*Math.sin(clock*.8+j*51));
      ctx.fillRect(px,py,size,size);
    }
    ctx.globalAlpha=1;
  }
  function interpolate(a,b,t,bend=0) {
    return {x:mix(a.x,b.x,t),y:mix(a.y,b.y,t)-bend*4*t*(1-t),r:mix(a.r,b.r,t)};
  }
  function sphere(center,profile,shape,amount,voice,opacity=1) {
    if (opacity<=0 || center.r<.2) return;
    const {x,y,r}=center;
    const d=r/.348;
    const rgb=colors[profile];
    ctx.globalAlpha=opacity;
    glow(x,y,r*2.4,rgb,.2);
    if (r<6) {
      glow(x,y,24,rgb,.8);
      ctx.fillStyle='#edfff4';
      ctx.beginPath(); ctx.arc(x,y,r,0,TAU); ctx.fill();
      return;
    }
    const size = d*ratio>440 ? 640 : 368;
    lens.resize(size);
    const texture = lens.render({
      clock:clock+position*2.5,turn:rotation+aim+profile*.72+position*1.45,
      tilt:tilt+position*.49,shape,amount,voice,profile,
      score:6.7-amount*2.1,quality:size===640 ? 1 : .38
    });
    const left=x-d/2,top=y-d/2;
    ctx.drawImage(texture,left,top,d,d);
    // Bright spots bleed into the surrounding darkness at two scales.
    low.clearRect(0,0,128,128);
    low.drawImage(texture,0,0,128,128);
    const softness=1-amount*.65;
    ctx.globalAlpha=opacity*.66*softness;
    ctx.filter='blur(3px)';
    ctx.drawImage(bloom,left,top,d,d);
    ctx.globalAlpha=opacity*.76*softness;
    ctx.filter='blur(16px)';
    ctx.drawImage(bloom,left,top,d,d);
    ctx.filter='none';
    ctx.globalAlpha=1;
  }
  // Suspended material catches light in the wake of the separating agents.
  // Paths are evaluated at scroll time so no trails are lost on a fast seek.
  function stream(from,to,bend,color,extent,opacity) {
    if (opacity<.01) return;
    ctx.save();
    ctx.strokeStyle=ctx.fillStyle='rgb('+color+')';
    const length=Math.hypot(to.x-from.x,to.y-from.y);
    const twist=clock*.53+position*2;
    for (let i=0;i<18;i++) {
      const d=i/18;
      ctx.beginPath();
      for (let k=0;k<=54;k++) {
        const t=extent*k/54, f=t*(1-t)*4;
        const cork=twist+t*TAU+d*TAU;
        const x=mix(from.x,to.x,t)+Math.sin(cork)*length*.04*f;
        const y=mix(from.y,to.y,t)-bend*f+Math.cos(cork)*length*.047*f;
        ctx.lineTo(x,y);
        if ((k+i*4)%7===0) {
          ctx.globalAlpha=opacity*(.48+.46*Math.cos(t*12-clock*3+d*7));
          ctx.fillRect(x,y,1.3,1.3);
        }
      }
      ctx.globalAlpha=.09*opacity;
      ctx.lineWidth=.6;
      ctx.stroke();
    }
    const head=(clock*.28)%1*extent;
    const pt=interpolate(from,to,head,bend);
    ctx.globalAlpha=opacity;
    glow(pt.x,pt.y,11,color,.8);
    ctx.restore();
  }

  function aura(center,strength) {
    if (strength<.01) return;
    const {x,y,r}=center;
    ctx.save();
    ctx.translate(x,y);
    ctx.rotate(-.32+Math.sin(clock*.25)*.18);
    ctx.strokeStyle='#ffd862';
    ctx.fillStyle='#ffecb4';
    for (let i=0;i<11;i++) {
      ctx.beginPath();
      const t=clock*.25+i*2.41;
      const a=r*(1.19+.035*i), b=r*(.23+.052*i);
      const angle=Math.sin(t)*.38;
      ctx.ellipse(0,0,a,b,angle,t,t+Math.PI*1.58);
      ctx.globalAlpha=strength*(.07+.025*Math.sin(t));
      ctx.lineWidth=.74;
      ctx.stroke();
      const px=a*Math.cos(t)*Math.cos(angle)-b*Math.sin(t)*Math.sin(angle);
      const py=a*Math.cos(t)*Math.sin(angle)+b*Math.sin(t)*Math.cos(angle);
      ctx.globalAlpha=strength*.8;
      glow(px,py,6,colors[0],.76);
      ctx.fillStyle='#fff1c6';
      ctx.beginPath();ctx.arc(px,py,i%3===0?1.5:.85,0,TAU);ctx.fill();
    }
    ctx.restore();
  }
  function speak(center,strength) {
    if (strength<.01) return;
    ctx.save();
    ctx.lineWidth=.9;
    ctx.strokeStyle='#ffe28a';
    ctx.translate(center.x,center.y);
    for (let i=0;i<10;i++) {
      ctx.globalAlpha=strength*(1-i/10)*.45;
      ctx.beginPath();
      for (let k=0;k<=160;k++) {
        const t=k/80-1;
        const w=Math.cos(t*7+i*.36+clock*2.2)*Math.sin(19*t-clock*3+i*.24);
        ctx.lineTo(t*center.r*1.76,w*center.r*.29*(1-t*t));
      }
      ctx.stroke();
    }
    ctx.restore();
  }
  let hovering=-1;
  function artwork(p,age) {
    atmosphere(p);
    const a=anchors;
    const open = reduced.matches ? 1 : Math.max(ease(.36,2.65,age),ease(0,.36,p));
    const pulse=1+.015*Math.sin(clock*1.8);
    const center=interpolate(a.origin,a.listener,ease(.16,.85,p),height*.052);
    center.r=(3+(center.r-3)*open)*pulse;
    const voice=ease(.44,.91,p)*(1-ease(1.1,1.48,p));
    const split=ease(1.15,1.96,p);
    const recall=ease(3.18,3.94,p);
    if (split<1) {
      center.r*=1-.78*split;
      aura(center,open*(1-ease(.08,.74,p)));
      sphere(center,0,0,0,voice*(.6+.4*Math.sin(clock*5)),1-ease(.25,.83,split));
      speak(center,voice);
    }
    if (split>0 && recall<1) {
      const wide=anchors['seed-0'].y===anchors['seed-2'].y;
      for (let i=0;i<3;i++) {
        const seed=a['seed-'+i];
        const from={...a.listener,r:a.listener.r*.55};
        const to={...a.reviewer,r:a.reviewer.r*.28};
        const bend=(i-1)*Math.min(width,height)*(wide?.14:.09);
        const start=interpolate(from,seed,split,bend);
        const pt=interpolate(start,to,recall,-bend);
        pt.r*=pulse*(hovering===i?1.08:1);
        const amount=ease(2.12+i*.06,2.83+i*.06,p)*(1-ease(3.17,3.67,p));
        stream(from,seed,bend,colors[i+1],split,Math.sin(split*Math.PI)*.88);
        stream(seed,to,-bend,colors[i+1],recall,Math.sin(recall*Math.PI)*.95);
        sphere(pt,i+1,i,amount,0,ease(0,.34,split)*(1-ease(.55,.99,recall)));
      }
    }
    if (recall>0) {
      const report=ease(4.15,4.93,p);
      const next=ease(5.15,5.8,p);
      const merged=interpolate(a.reviewer,a.archive,report,height*.045);
      const pt=interpolate(merged,a.guide,next,height*.085);
      const review=ease(3.53,3.98,p)*(1-ease(4.18,4.86,p));
      pt.r*=mix(pulse,1,next)*(.3+.7*recall);
      sphere(pt,0,3,review,0,ease(.22,.91,recall));
      aura(pt,report*(1-next));
    }
  }

  // Page scroll is the single source of truth for the seven keyframes.
  // The optional player advances this same scroll track, including holds
  // for reading. Touch, wheel or keyboard input immediately takes over.
  const titles=['Introduction','The question','The team','Parallel checks','Review','The findings','The console'];
  const rail=get('rail');
  const tracks=titles.map((title,i)=>{
    const button=document.createElement('button');
    button.setAttribute('aria-label',title);
    button.append(element('span',title),document.createElement('i'));
    button.onclick=()=>jump(i);
    rail.append(button);
    return button;
  });
  const advance=get('advance'), play=get('auto');
  const names=['Scroll to explore','Meet the agents','See the checks','Collect results','View findings','Try the console','FAQ'];
  const taskNames=agents.map(el=>el.querySelector('.task').textContent);
  const finished=['Citations found','No record match','Outcomes missing'];
  function reveal(el,value,offset=0) {
    el.style.opacity=value;
    el.style.transform=offset && !reduced.matches ? 'translateY('+offset+'px)' : '';
  }
  const answer=stage.querySelector('.reply');
  const question=get('question');
  const words=question.textContent.split(' ').map(word=>element('span',word+' '));
  question.replaceChildren(...words);
  const layers=[0,1,2,4,5,6];
  function captions(p) {
    const step=Math.min(6,Math.round(p));
    if (active!==step || !rail.querySelector('[aria-current]')) {
      active=step;
      tracks.forEach((button,i)=>{
        if (step===i) button.setAttribute('aria-current','step');
        else button.removeAttribute('aria-current');
      });
      advance.querySelector('span').textContent=names[step];
      if (step===1 && !muted) askAloud();
      if (step===6) researchConsole.enter();
    }
    get('progress').style.transform='scaleX('+clamp(p/6)+')';
    frames.forEach((el,i)=>{
      const k=layers[i],end=k===2?3:k;
      const delta=p-Math.min(end,Math.max(k,p));
      // On narrow screens the agents fly over the review copy on their way to
      // the reviewer, so that copy appears only once they have converged.
      const fade=k===6 ? ease(5.51,5.83,p) : k===4 && narrow.matches && delta<0 ?
        1-ease(.1,.24,-delta) : 1-ease(.31,.5,Math.abs(delta));
      // Only textual children move here. The layout anchors are never
      // displaced, even if a resize occurs in the middle of a transition.
      reveal(el,fade);
      el.inert=step!==k && !(k===2 && step===3);
      el.style.setProperty('--dy',reduced.matches?'0px':(-delta*64)+'px');
    });
    words.forEach((word,i)=>word.style.opacity=.14+.86*ease(.48+i*.038,.61+i*.038,p));
    reveal(answer,ease(.8,1,p),12*(1-ease(.8,1,p)));
    reveal(get('team-title'),1-ease(2.31,2.5,p));
    reveal(get('checks-title'),ease(2.5,2.69,p));
    get('team-title').setAttribute('aria-hidden',step===3);
    get('checks-title').setAttribute('aria-hidden',step!==3);
    agents.forEach((button,i)=>{
      const t=ease(2.12+i*.09,2.79+i*.1,p);
      button.querySelector('.bar i').style.transform='scaleX('+t+')';
      const task=button.querySelector('.task');
      const text=t===1 ? finished[i] : taskNames[i];
      if (task.textContent!==text) task.textContent=text;
      reveal(button.querySelector('.role'),ease(1.77+i*.04,1.91+i*.04,p)*(1-ease(3.1,3.33,p)));
    });
  }

  let destination=null;
  let hold=0,playProgress=0;
  function setAuto(enabled) {
    auto=enabled;
    play.querySelector('span').textContent=auto?'Pause story':active===6?'Replay story':'Play story';
    play.querySelector('use').setAttribute('href',auto?'#pause':'#play');
    play.setAttribute('aria-pressed',auto);
    if (auto) {
      playProgress=view();
      hold=Math.abs(Math.round(playProgress)-playProgress)<.18 ? 3.8 : 0;
      destination=null;
    }
    wake();
  }
  function manual() {
    destination=null;
    if (auto) setAuto(false);
  }
  function jump(step) {
    manual();
    if (step>6) {
      get('faq').scrollIntoView({behavior:reduced.matches?'instant':'smooth'});
      return;
    }
    const to=Math.max(0,step);
    if (reduced.matches) place(to);
    else destination={from:view(),to,at:stamp(),duration:1.65+Math.abs(view()-to)*.31};
    wake();
  }
  advance.onclick=()=>jump(active+1);
  play.onclick=()=>{
    if (!auto && active===6) {
      place(0);
      position=0;
      start=performance.now();
    }
    setAuto(!auto);
  };
  function drive(dt) {
    if (destination) {
      const {from,to,at,duration}=destination;
      const u=clamp((stamp()-at)/duration);
      place(mix(from,to,ease(0,1,u)));
      if (u===1) destination=null;
    } else if (auto) {
      if (hold>0) hold-=dt;
      else {
        const next=Math.floor(playProgress)+1;
        playProgress+=dt*.19;
        if (playProgress>=next) {
          playProgress=next;
          hold=[4,7,4,6,4,7,0][next];
        }
        if (playProgress>=6) {
          playProgress=6;
          setAuto(false);
        }
        place(playProgress);
      }
    }
  }
  window.addEventListener('wheel',manual,{passive:true});
  window.addEventListener('touchmove',manual,{passive:true});
  document.addEventListener('keydown',event=>{
    if (get('detail').open || event.target.matches('input,#output') || view()>6.3) return;
    if (event.key===' ' && event.target.closest('button')) return;
    if (['PageDown','PageUp','ArrowDown','ArrowUp','Home','End',' '].includes(event.key)) manual();
    if (['ArrowLeft','ArrowRight'].includes(event.key) && !event.altKey && !event.metaKey) {
      event.preventDefault();
      jump(active+(event.key==='ArrowLeft'?-1:1));
    }
  });
  document.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{
    manual();
    if (a.hash==='#console' || a.hash==='#top') {
      position=a.hash==='#console'?6:0;
      if (position===0) start=performance.now();
      wake();
    }
  }));
  get('shortcuts').addEventListener('click',manual);
  get('command').addEventListener('focus',manual);
  document.querySelectorAll('.wave').forEach(w=>{
    for (let i=0;i<5;i++) {
      const bar=document.createElement('i');
      bar.style.setProperty('--delay',(-i*.32)+'s');
      w.append(bar);
    }
  });

  // Drag horizontally to orbit. Vertical gestures remain browser scrolls.
  canvas.onpointerdown=e=>{
    pointer=e.pointerId;
    drag=e.clientX;
    canvas.setPointerCapture(pointer);
  };
  canvas.onpointermove=e=>{
    if (pointer===e.pointerId) {
      spin=(e.clientX-drag)*.009;
      rotation+=spin;
      drag=e.clientX;
      wake();
    } else if (!reduced.matches) {
      orbitX=(e.clientX/width-.5)*.45;
      orbitY=(e.clientY/height-.5)*.65;
    }
  };
  canvas.onlostpointercapture=()=>pointer=null;
  canvas.onpointerleave=()=>{orbitX=orbitY=0;};
  agents.forEach((el,i)=>{
    el.onpointerenter=()=>{hovering=i;wake();};
    el.onpointerleave=()=>{hovering=-1;wake();};
  });
  // Keep the document as the fullscreen target. This preserves native
  // scrolling, the console and modal focus during a presentation.
  const full=get('fullscreen');
  if (!document.fullscreenEnabled) full.hidden=true;
  full.onclick=async()=>{
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch { full.hidden=true; }
  };
  document.addEventListener('fullscreenchange',()=>{
    const expanded=!!document.fullscreenElement;
    full.title=expanded?'Exit fullscreen':'Enter fullscreen';
    full.setAttribute('aria-label',full.title);
    full.querySelector('use').setAttribute('href',expanded?'#collapse':'#expand');
    resize();
    wake();
  });

  let audio,master;
  const sound=get('sound');
  const Audio=window.AudioContext || window.webkitAudioContext;
  sound.hidden=!Audio;
  sound.setAttribute('aria-label','Toggle sound');
  function mixSound() {
    if (!master) return;
    const off=muted || !running || document.hidden || dialog.open;
    master.gain.setTargetAtTime(off?0:.052,audio.currentTime,.24);
    if (off && window.speechSynthesis?.speaking) speechSynthesis.cancel();
  }
  function askAloud() {
    if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) return;
    const voice=speechSynthesis.getVoices().find(v=>v.localService && v.lang.startsWith('en'));
    if (!voice || speechSynthesis.speaking) return;
    const speech=new SpeechSynthesisUtterance(question.textContent);
    speech.voice=voice;
    speech.rate=.96;
    speech.volume=.78;
    speechSynthesis.speak(speech);
  }
  sound.onclick=async()=>{
    if (!audio) {
      audio=new Audio();
      master=audio.createGain();
      master.gain.value=0;
      master.connect(audio.destination);
      [110,164.81,220.3,277.18,329.63].forEach((hz,i)=>{
        const tone=audio.createOscillator(), swell=audio.createOscillator();
        const level=audio.createGain(), depth=audio.createGain();
        tone.frequency.value=hz;
        swell.frequency.value=(i+1)/36;
        level.gain.value=.46/(1+i*.5);
        depth.gain.value=level.gain.value*.84;
        swell.connect(depth).connect(level.gain);
        tone.connect(level).connect(master);
        swell.start();
        tone.start();
      });
    }
    muted=!muted;
    await audio.resume();
    sound.setAttribute('aria-pressed',!muted);
    sound.lastElementChild.textContent=muted?'Sound off':'Sound on';
    mixSound();
    if (!muted && active===1) askAloud();
  };

  let aim=0,previous=-1;
  function paint(time) {
    frameId=null;
    if (!running || document.hidden || dialog.open) return;
    const elapsed=time-last;
    if (elapsed<25 && !reduced.matches) {wake();return;}
    last=time;
    const dt=Math.min(.12,elapsed/1000);
    drive(dt);
    const goal=view();
    const discrete=reduced.matches;
    position=discrete ? Math.min(6,Math.round(goal)) :
      mix(position,goal,1-Math.exp(-dt*12));
    if (Math.abs(position-goal)<.001) position=goal;
    if (position!==previous) {
      captions(position);
      previous=position;
      if (!auto) play.querySelector('span').textContent=active===6?'Replay story':'Play story';
    }
    if (!discrete) {
      clock+=dt*.58;
      aim=mix(aim,orbitX,.085);
      tilt=mix(tilt,orbitY,.085);
      if (pointer===null) {
        spin*=.89;
        rotation+=spin;
      }
    }
    artwork(position,(time-start)/1000);
    if (!discrete || auto || destination) wake();
  }
  function wake() {
    if (running && !frameId) frameId=requestAnimationFrame(paint);
  }
  function refit() {
    resize();
    previous=-1;
    wake();
  }
  resize();
  new ResizeObserver(refit).observe(stage);
  new IntersectionObserver(([entry])=>{
    running=entry.isIntersecting;
    if (!running) manual();
    mixSound();
    wake();
  }).observe(stage);
  new MutationObserver(()=>{
    if (dialog.open) manual();
    mixSound();
    wake();
  }).observe(dialog,{attributes:true,attributeFilter:['open']});
  document.addEventListener('visibilitychange',()=>{mixSound();wake();});
  window.addEventListener('scroll',wake,{passive:true});
  reduced.addEventListener('change',refit);
})();
