(function () {
  const canvas = document.createElement('canvas');
  canvas.id = 'auth-bg';
  canvas.setAttribute('aria-hidden', 'true');
  document.body.prepend(canvas);
  const context = canvas.getContext('2d');
  if (!context) return;

  function colorWithAlpha(value, alpha) {
    const match = value.match(/^#([\da-f]{2})([\da-f]{2})([\da-f]{2})$/i);
    if (!match) return `rgba(22,71,98,${alpha})`;
    const red = parseInt(match[1], 16);
    const green = parseInt(match[2], 16);
    const blue = parseInt(match[3], 16);
    return `rgba(${red},${green},${blue},${alpha})`;
  }

  function draw() {
    const ratio = window.devicePixelRatio || 1;
    const width = window.innerWidth;
    const height = window.innerHeight;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    canvas.style.width = `${width}px`;
    canvas.style.height = `${height}px`;
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    context.clearRect(0, 0, width, height);
    context.strokeStyle = colorWithAlpha(getComputedStyle(document.documentElement).getPropertyValue('--bc-primary').trim(), 0.18);
    context.lineWidth = 1;

    const spacing = 164;
    const mark = 6;
    for (let x = 28; x < width; x += spacing) {
      for (let y = 28; y < height; y += spacing) {
        context.beginPath();
        context.moveTo(x - mark, y);
        context.lineTo(x + mark, y);
        context.moveTo(x, y - mark);
        context.lineTo(x, y + mark);
        context.stroke();
      }
    }
  }

  draw();
  window.addEventListener('resize', draw, {passive: true});
})();
