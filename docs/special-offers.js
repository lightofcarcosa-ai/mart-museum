const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const visibility = new IntersectionObserver(entries => {
  for (const entry of entries) {
    entry.target.toggleAttribute('data-onscreen', entry.isIntersecting);
  }
}, { threshold: 0.15 });

for (const gallery of document.querySelectorAll('[data-gallery]')) {
  const controls = gallery.querySelector('.offer-gallery__controls');
  if (!controls) continue;
  const images = [...gallery.querySelectorAll('img')];
  const position = controls.querySelector('[data-position]');
  const track = gallery.querySelector('.offer-gallery__track');
  let index = 0;

  function move(step) {
    images[index].classList.remove('is-current');
    images[index].setAttribute('aria-hidden', 'true');
    index = (index + step + images.length) % images.length;
    track.style.transform = 'translateX(' + (-100 * index) + '%)';
    images[index].classList.add('is-current');
    images[index].removeAttribute('aria-hidden');
    position.textContent = (index + 1) + ' / ' + images.length;
  }

  let touchStart;
  track.addEventListener('touchstart', event => {
    touchStart = event.touches.length === 1 ? event.touches[0] : null;
  }, { passive: true });
  track.addEventListener('touchend', event => {
    if (!touchStart || event.touches.length) return;
    const dx = event.changedTouches[0].clientX - touchStart.clientX;
    const dy = event.changedTouches[0].clientY - touchStart.clientY;
    touchStart = null;
    if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy)) move(dx < 0 ? 1 : -1);
  });
  controls.querySelector('[data-prev]').addEventListener('click', () => move(-1));
  controls.querySelector('[data-next]').addEventListener('click', () => move(1));
  controls.hidden = false;
  visibility.observe(gallery);
  setInterval(() => {
    if (!reducedMotion.matches && !document.hidden && gallery.hasAttribute('data-onscreen') && !gallery.matches(':hover, :focus-within')) move(1);
  }, 5000);
}
