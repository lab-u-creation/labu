/* Download and play the supplied film only after an explicit request. */
(() => {
  'use strict';
  const dialog = document.getElementById('ma-gear-video-dialog');
  if (!dialog || typeof dialog.showModal !== 'function') return;
  const video = dialog.querySelector('video');
  const message = dialog.querySelector('[data-video-error]');
  let opener = null;

  document.querySelectorAll('[data-video-open]').forEach(link => {
    link.addEventListener('click', event => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      opener = link;
      message.hidden = true;
      dialog.showModal();
      document.body.classList.add('ma-video-open');
      if (!video.getAttribute('src')) video.src = video.dataset.videoSrc;
      // The click is a deliberate play request. Native controls remain usable
      // when the browser declines playback or the visitor prefers to pause.
      video.play().catch(() => {});
    });
  });
  function stopPlayback() {
    video.pause();
    if (video.readyState > 0) video.currentTime = 0;
    document.body.classList.remove('ma-video-open');
  }
  function closeVideo() {
    // Stop audio synchronously, without waiting for the native close event.
    stopPlayback();
    if (dialog.open) dialog.close();
  }
  dialog.querySelector('[data-video-close]').addEventListener('click', closeVideo);
  dialog.addEventListener('cancel', event => {
    event.preventDefault();
    closeVideo();
  });
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) closeVideo();
  });
  dialog.addEventListener('close', () => {
    stopPlayback();
    opener?.focus({ preventScroll: true });
  });
  video.addEventListener('error', () => { message.hidden = false; });
})();
