// Overview video: switch between the 3D and 2D cuts of the same 25-second film.
// Both cuts share a timeline, so the switch keeps the playback position.
(() => {
  const video=document.getElementById('overview');
  const buttons=[...document.querySelectorAll('.video-style button')];
  if (!video || !buttons.length) return;
  function choose(style) {
    const src='media/overview-'+style+'.mp4';
    buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.style===style)));
    if (video.getAttribute('src')===src) return;
    const time=video.currentTime, playing=!video.paused && !video.ended;
    video.poster='media/overview-'+style+'.jpg';
    video.src=src;
    if (time>0 || playing) {
      video.addEventListener('loadedmetadata',()=>{
        video.currentTime=Math.min(time,video.duration||time);
        if (playing) video.play().catch(()=>{});
      },{once:true});
      video.load();
    }
  }
  buttons.forEach(b=>b.addEventListener('click',()=>choose(b.dataset.style)));
})();
