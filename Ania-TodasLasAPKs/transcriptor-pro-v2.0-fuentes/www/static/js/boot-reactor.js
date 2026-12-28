// ═══════════════════════════════════════════════════════════════════
//  ANIA v7.5 · BOOT — pantalla de carga: SOLO el reactor animado
//  con runas mágicas orbitando + "solo creado por" y su nombre.
//
//  · Las runas NO son texto: se dibujan como trazos vectoriales
//    (líneas al estilo Elder Futhark) → se ven igual en cualquier
//    móvil, sin depender de fuentes rúnicas que Android no trae.
//  · Toque en cualquier parte = despertar (desbloquea la voz).
//  · La animación se detiene sola al desaparecer #boot.
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';

  // ── Runas Elder Futhark como segmentos de línea (coordenadas 0..1,
  //    y hacia abajo positivo; se escalan al tamaño del glifo) ──
  // nombre: [ [x1,y1,x2,y2], ... ]
  const RUNAS = {
    fehu:    [[.5,0,.5,1],[.5,.2,.85,.45],[.5,.5,.85,.75]],
    uruz:    [[.5,1,.5,.05],[.5,.15,.85,.5],[.85,.5,.85,.8]],
    thurisaz: [[.5,0,.5,1],[.5,.2,.85,.35],[.85,.35,.5,.5]],
    ansuz:   [[.5,0,.5,1],[.5,.15,.85,.4],[.5,.4,.85,.65]],
    raidho:  [[.5,0,.5,1],[.5,.15,.85,.4],[.85,.4,.5,.65]],
    kenaz:   [[.5,1,.85,.2],[.5,.55,.85,-.25]],
    gebo:    [[.15,.15,.85,.85],[.85,.15,.15,.85]],
    wunjo:   [[.5,0,.5,1],[.5,.15,.85,.4],[.85,.4,.5,.65]],
    hagalaz: [[.5,0,.5,1],[.5,.3,.2,.55],[.5,.3,.8,.55]],
    naudiz:  [[.5,0,.5,1],[.2,.2,.8,.8]],
    isa:     [[.5,0,.5,1]],
    sowilo:  [[.8,0,.2,.4],[.2,.4,.8,.6],[.8,.6,.2,1]],
    tiwaz:   [[.5,1,.5,0],[.5,.15,.2,.45],[.5,.15,.8,.45]],
    berkana: [[.5,1,.5,0],[.5,.55,.85,.75],[.85,.75,.5,1]],
    ehwaz:   [[.5,0,.5,1],[.5,.2,.85,.45],[.85,.45,.5,.7]],
    mannaz:  [[.5,0,.5,1],[.2,.2,.8,.5],[.2,.5,.8,.8]],
    laguz:   [[.5,1,.5,0],[.5,.15,.8,.4]],
    ingwaz:  [[.2,.5,.5,.2],[.5,.2,.8,.5],[.8,.5,.5,.8],[.5,.8,.2,.5]],
    dagaz:   [[.15,.15,.85,.85],[.85,.15,.15,.85]],
    othala:  [[.2,1,.5,.6],[.5,.6,.2,.25],[.2,.25,.5,-.15],[.5,-.15,.8,.25]]
  };
  const NOMBRES = Object.keys(RUNAS);

  function inicia() {
    const cv = document.getElementById('bootReactor');
    const boot = document.getElementById('boot');
    if (!cv || !cv.getContext) return;
    const ctx = cv.getContext('2d');
    const W = 440, cx = W / 2, cy = W / 2;
    let t = 0, ultimo = 0, vivo = true;

    // toque en cualquier parte = despertar (una sola vez)
    if (boot) {
      boot.addEventListener('click', () => {
        if (typeof window.despertar === 'function') { try { window.despertar(); } catch (e) { } }
      });
    }
    // el aviso "toca la pantalla" aparece a los 1.4 s
    setTimeout(() => {
      const toca = document.getElementById('bootToca');
      if (toca && document.getElementById('boot')) toca.classList.remove('hidden');
    }, 1400);

    // un glifo rúnico (posición orbital, tamaño, brillo pulsante)
    function runa(nombre, x, y, tam, alfa, color, giro) {
      const segs = RUNAS[nombre];
      if (!segs) return;
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(giro);
      ctx.scale(tam, tam);
      ctx.strokeStyle = color;
      ctx.globalAlpha = alfa;
      ctx.lineWidth = 1.7 / tam;
      ctx.lineCap = 'round';
      ctx.shadowColor = color;
      ctx.shadowBlur = 8;
      ctx.beginPath();
      for (const s of segs) { ctx.moveTo(s[0] - .5, s[1] - .5); ctx.lineTo(s[2] - .5, s[3] - .5); }
      ctx.stroke();
      ctx.restore();
      ctx.shadowBlur = 0;
      ctx.globalAlpha = 1;
    }

    function frame(ts) {
      if (!vivo || !document.getElementById('bootReactor')) { vivo = false; return; }
      requestAnimationFrame(frame);
      if (ts - ultimo < 33) return;             // ~30 fps
      const dt = Math.min(ts - ultimo, 120) / 1000;
      ultimo = ts; t += dt;

      // colores del reactor: verde ania + acentos cian/violeta
      const G = '45,224,138', C = '34,211,238', V = '124,58,237';
      const pulso = 0.5 + 0.5 * Math.sin(t * 2.2);

      ctx.clearRect(0, 0, W, W);

      // halo respirando
      const halo = ctx.createRadialGradient(cx, cy, 6, cx, cy, 170 + pulso * 14);
      halo.addColorStop(0, 'rgba(' + G + ',.20)');
      halo.addColorStop(0.55, 'rgba(' + G + ',.05)');
      halo.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = halo;
      ctx.fillRect(0, 0, W, W);

      // núcleo brillante
      const rN = 24 + pulso * 7;
      const nucleo = ctx.createRadialGradient(cx, cy, 2, cx, cy, rN);
      nucleo.addColorStop(0, 'rgba(255,255,255,.95)');
      nucleo.addColorStop(0.45, 'rgba(' + G + ',.85)');
      nucleo.addColorStop(1, 'rgba(' + G + ',.05)');
      ctx.beginPath(); ctx.arc(cx, cy, rN, 0, 6.2832);
      ctx.fillStyle = nucleo; ctx.fill();

      // anillos punteados girando (el estilo del reactor clásico)
      ctx.lineWidth = 1.2;
      ctx.strokeStyle = 'rgba(' + G + ',.5)';
      ctx.setLineDash([9, 13]); ctx.lineDashOffset = -t * 26;
      ctx.beginPath(); ctx.arc(cx, cy, 62, 0, 6.2832); ctx.stroke();
      ctx.strokeStyle = 'rgba(' + C + ',.34)';
      ctx.setLineDash([4, 22]); ctx.lineDashOffset = t * 16;
      ctx.beginPath(); ctx.arc(cx, cy, 96, 0, 6.2832); ctx.stroke();
      ctx.strokeStyle = 'rgba(' + V + ',.30)';
      ctx.setLineDash([26, 15]); ctx.lineDashOffset = -t * 8;
      ctx.beginPath(); ctx.arc(cx, cy, 132, 0, 6.2832); ctx.stroke();
      ctx.setLineDash([]);

      // partículas orbitando
      for (let i = 0; i < 4; i++) {
        const a = t * (0.5 + i * 0.22) * (i % 2 ? -1 : 1) + i * 1.7;
        const px = cx + Math.cos(a) * (74 + i * 20), py = cy + Math.sin(a) * (74 + i * 20);
        ctx.beginPath(); ctx.arc(px, py, 2.3, 0, 6.2832);
        ctx.fillStyle = 'rgba(' + G + ',.75)'; ctx.fill();
      }

      // ── RUNAS MÁGICAS: dos órbitas, velocidades opuestas, brillo pulsante ──
      const total = 20;
      for (let i = 0; i < total; i++) {
        const anilloExterno = i % 2 === 0;                 // alternadas entre 2 anillos
        const radio = anilloExterno ? 172 : 138;
        const vel = anilloExterno ? 0.16 : -0.11;
        const ang = (i / total) * 6.2832 + t * vel * (anilloExterno ? 1 : -1) + (anilloExterno ? 0 : .31);
        const x = cx + Math.cos(ang) * radio;
        const y = cy + Math.sin(ang) * radio * 0.94;       // elipse sutil, más viva
        const brillo = 0.30 + 0.55 * (0.5 + 0.5 * Math.sin(t * 1.9 + i * 0.8));
        const color = i % 3 === 0 ? 'rgba(' + C + ',1)'
                    : i % 3 === 1 ? 'rgba(' + G + ',1)' : 'rgba(' + V + ',1)';
        runa(NOMBRES[i % NOMBRES.length], x, y, 13.5, brillo, color, 0);
      }
      // tres runas "madres" más grandes y fijas alrededor, como círculo de invocación
      [0, 1, 2].forEach(i => {
        const ang = -Math.PI / 2 + i * (6.2832 / 3) + Math.sin(t * 0.35) * 0.04;
        const x = cx + Math.cos(ang) * 196, y = cy + Math.sin(ang) * 196;
        runa(NOMBRES[(i * 7) % NOMBRES.length], x, y, 17, 0.55 + 0.25 * Math.sin(t * 1.3 + i * 2),
             'rgba(' + G + ',1)', 0);
      });
    }
    requestAnimationFrame(frame);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', inicia);
  else inicia();
})();
