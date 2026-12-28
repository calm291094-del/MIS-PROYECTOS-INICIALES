#!/usr/bin/env node
// ═══════════════════════════════════════════════════════════════════
//  PRUEBA DE LAS 8 PLANTILLAS DE ANIA TRANSCRIPTOR PRO (Node, sin DOM)
//  Genera un documento por plantilla desde UNA transcripción de ejemplo
//  y verifica que cada uno sea coherente y completo.
// ═══════════════════════════════════════════════════════════════════
'use strict';
const fs = require('fs');
const vm = require('vm');

const ctx = { window: {}, console };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(__dirname + '/apk/assets/www/static/js/plantillas.js', 'utf8'), ctx);
const T = ctx.window.ANIA_TPL;

// transcripción de ejemplo (como sale del dictado, en minúsculas y sin puntuación fina)
const TRANSCRIPCION = `buena tarde a todos empezamos la reunión de coordinación de la línea de producción
estuvieron presentes maria perez carlos diaz y quien les habla la reunión fue en la sala de reuniones de la fábrica
primero se revisó el informe de ventas del mes de diciembre y las ventas subieron un ocho por ciento respecto a noviembre
se decidió ampliar el turno nocturno de la línea dos a partir del próximo lunes
carlos diaz se encarga de preparar el nuevo cronograma de turnos y entregarlo antes del viernes
falta definir el presupuesto de la campaña de marzo quedó pendiente para la próxima reunión
la reunión terminó a las cuatro de la tarde. se acordó volver a reunirse el veinte de enero`;

let fallos = 0;
const chk = (cond, nombre) => {
  console.log((cond ? '✓' : '✗ FALLO') + ' ' + nombre);
  if (!cond) fallos++;
};

console.log('═══ API de plantillas ═══');
chk(T.listar().length === 8, 'hay exactamente 8 plantillas (' + T.listar().length + ')');

const METAS = {
  titulo: 'Reunión de coordinación de enero',
  fecha: T.hoy(),
  participantes: 'María Pérez, Carlos Díaz y yo',
  lugar: 'Sala de reuniones de la fábrica',
  asignatura: 'Biología, 11no grado',
  docente: 'lic. Ana Rodríguez',
  entrevistado: 'doña Rosa García',
  entrevistador: 'Carlos',
  periodo: 'semana del 6 al 10 de enero',
  origen: 'Reunión del consejo de dirección',
  objetivo: 'Comprobar el comportamiento del turno nocturno'
};

const REGLAS = {
  acta_trabajo: ['ACTA DE REUNIÓN DE TRABAJO', 'ASUNTOS TRATADOS', 'DECISIONES', 'TAREAS', 'TRANSCRIPCIÓN COMPLETA'],
  acta_equipo: ['ACTA DE REUNIÓN DE EQUIPO', 'ACUERDOS', 'COMPROMISOS', 'TRANSCRIPCIÓN COMPLETA'],
  informe_clase: ['INFORME DE CLASE', 'PUNTOS CLAVE', 'TRANSCRIPCIÓN COMPLETA'],
  entrevista: ['ENTREVISTA ESTRUCTURADA', 'TEMA CENTRAL', 'TRANSCRIPCIÓN ÍNTEGRA'],
  tareas: ['INFORME DE TAREAS', 'RESUMEN DE AVANCES', 'TAREAS EN CURSO', 'TRANSCRIPCIÓN COMPLETA'],
  resumen: ['RESUMEN EJECUTIVO', 'IDEAS PRINCIPALES', 'CONCLUSIONES', 'TRANSCRIPCIÓN COMPLETA'],
  practica: ['INFORME DE PRÁCTICA', 'OBJETIVO', 'PROCEDIMIENTO OBSERVADO', 'TRANSCRIPCIÓN COMPLETA'],
  blanco: ['NOTAS SUELTAS DE ENERO', 'TRANSCRIPCIÓN COMPLETA']
};

for (const p of T.listar()) {
  const nombre = p.nombre;
  const m = Object.assign({}, METAS);
  // blanco no lleva título en el encabezado → pon uno para probar
  if (p.clave === 'blanco') m.titulo = 'Notas sueltas de enero';
  const e = T.estructura(p.clave, m, TRANSCRIPCION);
  const txt = T.texto(e);
  const md = T.markdown(e);
  console.log('\n═══ ' + nombre + ' (' + p.clave + ') ═══');
  const reglas = REGLAS[p.clave] || [];
  for (const r of reglas) chk(txt.toUpperCase().includes(r.toUpperCase()), 'sección «' + r + '» presente');
  chk(txt.includes('Título: ' + m.titulo), 'metadato Título dentro del documento');
  chk(txt.includes('Fecha: '), 'metadato Fecha dentro del documento');
  if (p.campos.some(c => c.id === 'participantes'))
    chk(txt.includes('Participantes: ' + m.participantes), 'metadato Participantes');
  chk(txt.includes('se decidió ampliar el turno nocturno'.toUpperCase().slice(0, 20)) ||
      txt.toLowerCase().includes('se decidió ampliar'), 'contenido real de la transcripción aparece');
  chk(txt.includes('Carlos Andres Lorenzo Marro'), 'crédito del creador');
  chk(md.startsWith('# ') && md.includes('## '), 'Markdown válido (encabezados # y ##)');
  // sin texto vacío ni NaN/undefined
  chk(!/undefined|NaN/.test(txt + md), 'sin undefined/NaN');
  // coherencia: el doc tiene sustancia (la plantilla blanco es mínima por diseño)
  chk(txt.length > 600 && txt.split('\n').length >= 8,
      'documento sustancioso (' + txt.length + ' caracteres, ' + txt.split('\n').length + ' líneas)');
}

// coherencia fina sobre el acta: cada frase vive en UNA sección (+ su copia en la transcripción)
const acta = T.texto(T.estructura('acta_trabajo', METAS, TRANSCRIPCION));
const ocurrencias = (s) => acta.toLowerCase().split(s).length - 1;
chk(ocurrencias('se decidió ampliar') === 2,
    'frase de decisión: 1 vez en su sección + 1 en la transcripción (' + ocurrencias('se decidió ampliar') + ')');
chk(ocurrencias('se encarga de preparar el nuevo cronograma') === 2,
    'frase de tarea: 1 vez en su sección + 1 en la transcripción');
chk(ocurrencias('ventas subieron un ocho por ciento') === 2,
    'frase de asunto: 1 vez en su sección + 1 en la transcripción');

console.log('\n═══ muestra: ACTA DE REUNIÓN DE TRABAJO (primeras 22 líneas) ═══');
const demo = T.texto(T.estructura('acta_trabajo', METAS, TRANSCRIPCION));
console.log(demo.split('\n').slice(0, 22).join('\n'));

console.log(fallos === 0 ? '\n✅ TODAS LAS PLANTILLAS PASARON' : '\n⚠ ' + fallos + ' FALLOS');
process.exit(fallos ? 1 : 0);
