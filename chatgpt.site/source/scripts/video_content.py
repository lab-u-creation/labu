"""Progressively enhanced player for the owner's M&A GEAR introduction video."""

VIDEO_PATH = '/assets/video/ma-gear-introduction.mp4'


def video_link():
    return f'''<a class="ma-video-link" href="{VIDEO_PATH}" target="_blank" rel="noopener noreferrer" data-video-open aria-haspopup="dialog" aria-controls="ma-gear-video-dialog"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="1.4"></circle><path d="m10 7 7 5-7 5Z" fill="currentColor"></path></svg><span>紹介動画を見る</span><small>30秒</small></a>'''


def video_dialog():
    return f'''<dialog class="ma-video-dialog" id="ma-gear-video-dialog" aria-labelledby="ma-video-title" aria-describedby="ma-video-description">
      <div class="ma-video-header"><div><p>CONSULTING / M&amp;A GEAR</p><h2 id="ma-video-title">30秒でわかる M&amp;A GEAR</h2></div><button type="button" class="ma-video-close" data-video-close aria-label="動画を閉じる"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18" stroke="currentColor" stroke-width="1.6"></path></svg></button></div>
      <video class="ma-video-player" controls playsinline preload="none" poster="/assets/video/ma-gear-poster.webp" data-video-src="{VIDEO_PATH}" width="720" height="1280" aria-label="M&A GEARのサービス紹介動画"><p><a href="{VIDEO_PATH}">M&amp;A GEARの紹介動画を開く</a></p></video>
      <p class="ma-video-description" id="ma-video-description">戦略から買収後の統合支援まで。<br>御社のM&amp;Aを進める、専任チームの支援をご紹介します。</p>
      <p class="ma-video-fallback" data-video-error hidden>動画を読み込めませんでした。<a href="{VIDEO_PATH}" target="_blank" rel="noopener noreferrer">動画を直接開く</a></p>
    </dialog>'''
