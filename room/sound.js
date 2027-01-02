// iPhones mute a web page's sound when the phone is on silent, and freeze it after a call or a visit to another app.
// state() gives [the audio context or undefined, is sound on].
export const sessionFor = (on) => { try { if (navigator.audioSession) navigator.audioSession.type = on ? "playback" : "auto"; } catch { /* older iPhone: the silent switch wins */ } };
export const keepSound = (state) => {
  const wake = () => { const [ac, on] = state(); if (ac && on && !document.hidden && ac.state !== "running") ac.resume().catch(() => {}); };
  for (const e of ["touchend", "click", "keydown"]) addEventListener(e, wake, { capture: true, passive: true });
  addEventListener("pageshow", wake);
  document.addEventListener("visibilitychange", () => { if (document.hidden) state()[0]?.suspend().catch(() => {}); else wake(); });   // never plays from a locked phone
};
