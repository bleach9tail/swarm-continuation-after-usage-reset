// The app parts: keeps the whole game on the iPad so it opens without internet, and shows how to add it to the Home Screen.
(() => {
  const inApp = matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches || navigator.standalone === true;
  addEventListener('gesturestart', e => e.preventDefault()); // no accidental page zoom
  navigator.storage?.persist?.().catch(() => { });
  const note = document.createElement('span'); note.id = 'offl'; note.hidden = true; note.setAttribute('role', 'status'); document.querySelector('.tcard').append(note);
  const tell = t => { note.textContent = t; note.hidden = !t; };
  if ('serviceWorker' in navigator) {
    const had = !!navigator.serviceWorker.controller;
    navigator.serviceWorker.addEventListener('message', e => { if (had) return; const { n, of, ok } = e.data || {}; tell(ok ? 'Ready to play without internet.' : `Saving the game to this device: ${Math.round(n / of * 100)}%`); });
    navigator.serviceWorker.register('sw.js').then(r => { if (r.active) r.update().catch(() => { }); }).catch(() => tell('Needs internet to play.'));
  }
  if (!inApp && navigator.maxTouchPoints > 1) {
    const d = document.createElement('div'); d.id = 'howto';
    d.innerHTML = '<p>Make it an app: tap <b>Share</b> <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-label="Share"><path d="M12 15V3M8 7l4-4 4 4M7 11H5v10h14V11h-2"/></svg> in Safari, then <b>Add to Home Screen</b>. Open it from there to play full screen.</p><button class="btn">Got it</button>';
    d.querySelector('button').onclick = () => d.remove(); document.body.append(d);
  }
})();
