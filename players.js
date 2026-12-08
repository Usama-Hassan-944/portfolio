(() => {
  document.addEventListener('play', (event) => {
    if (!(event.target instanceof HTMLVideoElement)) return;
    for (const video of document.querySelectorAll('video')) if (video !== event.target && !video.paused) video.pause();
  }, true);
  document.addEventListener('error', (event) => {
    const target = event.target;
    if (!(target instanceof HTMLVideoElement) && !(target instanceof HTMLSourceElement && !target.nextElementSibling?.matches("source"))) return;
    const player = target instanceof HTMLVideoElement ? target : target.parentElement;
    if (!(player instanceof HTMLVideoElement) || player.nextElementSibling?.classList.contains('playback-note')) return;
    const note = document.createElement('p');
    note.className = 'playback-note';
    note.setAttribute('role','status');
    note.textContent = 'This clip could not load. The project notes and screenshots are still available below.';
    player.after(note);
  }, true);
})();
