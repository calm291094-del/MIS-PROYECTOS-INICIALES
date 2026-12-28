// ═══════════════════════════════════════════════════════════════════
//  ANIA TRANSCRIPTOR PRO · PLANTILLAS (v2.0)
//  8 plantillas embebidas + generador de documento estructurado a
//  partir de la transcripción y los metadatos. TODO offline, sin CDNs.
//  API pública (probable con Node, sin DOM):
//    ANIA_TPL.listar()                → lista de plantillas
//    ANIA_TPL.por(clave)              → una plantilla
//    ANIA_TPL.estructura(clave,m,t)   → documento estructurado
//    ANIA_TPL.texto(estructura)       → texto plano (editor/PDF/TXT)
//    ANIA_TPL.markdown(estructura)    → versión Markdown
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';

  var CREADOR = 'Generado con Ania Transcriptor Pro · solo creado por Carlos Andres Lorenzo Marro';

  // ── utilidades de análisis del texto dictado ──
  function frases(texto) {
    var bruto = (texto || '').replace(/\r/g, '').trim();
    if (!bruto) return [];
    // 1) cada línea dictada (o pegada) es un segmento independiente
    var segmentos = bruto.split('\n');
    // 2) dentro de cada segmento, corta frases por . ! ? y por longitud
    var brutas = [];
    for (var s = 0; s < segmentos.length; s++) {
      var seg = segmentos[s].trim();
      if (!seg) continue;
      if (seg.length > 220) {
        // dictado sin "punto": trocea por palabras cerca de los 160 caracteres
        var palabras = seg.split(' '), linea = '';
        for (var w = 0; w < palabras.length; w++) {
          var prueba = linea ? linea + ' ' + palabras[w] : palabras[w];
          if (prueba.length > 160 && linea) { brutas.push(linea); linea = palabras[w]; }
          else linea = prueba;
        }
        if (linea) seg = linea;
        else continue;
      }
      var actual = '';
      for (var i = 0; i < seg.length; i++) {
        var c = seg.charAt(i);
        actual += c;
        if (c === '.' || c === '!' || c === '?') {
          var sig = seg.charAt(i + 1);
          if (!sig || sig === ' ') {
            brutas.push(actual.trim());
            actual = '';
            while (i + 1 < seg.length && seg.charAt(i + 1) === ' ') i++;
          }
        }
      }
      if (actual.trim()) brutas.push(actual.trim());
    }
    var out = [];
    for (var j = 0; j < brutas.length; j++) {
      var f = brutas[j].replace(/^[,;:\-–—•]+\s*/, '').replace(/\.$/, '');
      if (f.length > 1) out.push(f.charAt(0).toUpperCase() + f.slice(1));
    }
    return out.length ? out : [bruto.charAt(0).toUpperCase() + bruto.slice(1)];
  }

  function separaParrafos(texto) {
    var bruto = (texto || '').replace(/\r/g, '');
    var parrs = bruto.split(/\n\s*\n/);
    var out = [];
    for (var i = 0; i < parrs.length; i++) {
      var p = parrs[i].replace(/\n/g, ' ').trim();
      if (p) out.push(p);
    }
    return out;
  }

  function contiene(f, re) { return re.test(f); }

  function escoge(frasesArr, regex) {
    var out = [];
    for (var i = 0; i < frasesArr.length; i++)
      if (contiene(frasesArr[i], regex)) out.push(frasesArr[i]);
    return out;
  }

  function resto(frasesArr, usadas) {
    var out = [];
    for (var i = 0; i < frasesArr.length; i++)
      if (usadas.indexOf(frasesArr[i]) < 0) out.push(frasesArr[i]);
    return out;
  }

  function comoItems(arr) {
    if (!arr || !arr.length) return [];
    // agrupa de a 2 frases por punto, con puntuación correcta entre ellas
    var items = [], actual = '';
    for (var i = 0; i < arr.length; i++) {
      var f = arr[i].replace(/\.$/, '');
      if (!actual) { actual = f; continue; }
      if ((actual + ' ' + f).length < 190) {
        actual = actual + (/[.!?]$/.test(actual) ? ' ' : '. ') + f;
      } else { items.push(actual + '.'); actual = f; }
    }
    if (actual) items.push(actual + '.');
    return items;
  }

  function listaOL(items) {
    if (!items || !items.length) return ['(sin contenido detectado — puedes escribirlo aquí)'];
    var out = [];
    for (var i = 0; i < items.length; i++) out.push('- ' + items[i]);
    return out;
  }

  // ── los 8 campos que comparten las plantillas ──
  var CAMPOS_BASE = [
    { id: 'titulo', label: 'Título', placeholder: 'ej.: Reunión de coordinación de enero' },
    { id: 'fecha', label: 'Fecha', placeholder: 'ej.: 10 de enero de 2026' },
    { id: 'participantes', label: 'Participantes', placeholder: 'ej.: María Pérez, Carlos Díaz y yo' }
  ];

  // ── heurística común: reparte las frases de la transcripción ──
  // sin duplicar: cada frase cae en UN solo grupo (decisiones → tareas → cierre → resto)
  function analiza(texto) {
    var fs = frases(texto);
    var decis = escoge(fs, /decidi|decid[íi]|acord|se aprueba|aprobado|quedamos en|quedó en|concluimos|conclusi/i);
    var usadas = decis;
    var tareas = escoge(resto(fs, usadas),
      /falta|pendiente|hay que|debo|debemos|se encarga|encargad|responsable|entregar|entrega|tarea|preparar|cronograma|próxima (reuni|semana|clase)|antes del (lunes|martes|mi[eé]rcoles|jueves|viernes)/i);
    usadas = usadas.concat(tareas);
    var cierre = escoge(resto(fs, usadas),
      /conclu|en resumen|en definitiva|finalmente|para terminar|terminó|recomend/i);
    usadas = usadas.concat(cierre);
    var demas = resto(fs, usadas);
    // ideas principales: las frases restantes más largas primero
    var ideas = demas.slice().sort(function (a, b) { return b.length - a.length; }).slice(0, 8);
    ideas.sort(function (a, b) { return demas.indexOf(a) - demas.indexOf(b); });
    return { frases: fs, decisiones: comoItems(decis), tareas: comoItems(tareas),
             cierre: comoItems(cierre), ideas: comoItems(ideas), demas: demas };
  }

  function bloqueDatos(m, extra) {
    var l = [];
    l.push('Título: ' + (m.titulo || 'Documento sin título'));
    l.push('Fecha: ' + (m.fecha || '(completa la fecha)'));
    if (m.participantes) l.push('Participantes: ' + m.participantes);
    if (extra) for (var i = 0; i < extra.length; i++) {
      var e = extra[i];
      if (m[e.id]) l.push(e.label + ': ' + m[e.id]);
    }
    return l;
  }

  function sec(t, items) { return { titulo: t, lineas: listaOL(items) }; }

  // ═══════════ LAS 8 PLANTILLAS ═══════════
  var PLANTILLAS = [

    {
      clave: 'acta_trabajo', nombre: 'Acta de reunión de trabajo', icono: '📋',
      desc: 'Acta formal: asuntos tratados, decisiones y tareas con responsables.',
      campos: CAMPOS_BASE.concat([{ id: 'lugar', label: 'Lugar', placeholder: 'ej.: sala de reuniones de la fábrica' }]),
      generar: function (m, texto) {
        var a = analiza(texto);
        var extra = [{ id: 'lugar', label: 'Lugar' }];
        return {
          encabezado: '■ ACTA DE REUNIÓN DE TRABAJO',
          datos: bloqueDatos(m, extra),
          secciones: [
            sec('ASUNTOS TRATADOS', a.ideas.length ? a.ideas : comoItems(a.demas.slice(0, 6))),
            sec('DECISIONES', a.decisiones),
            sec('TAREAS Y RESPONSABLES', a.tareas),
            sec('TRANSCRIPCIÓN COMPLETA', null, texto)
          ],
          transcripcion: texto
        };
      }
    },

    {
      clave: 'acta_equipo', nombre: 'Acta de reunión de equipo', icono: '🤝',
      desc: 'Acta breve de equipo: asistentes, acuerdos y compromisos de la semana.',
      campos: CAMPOS_BASE.concat([{ id: 'lugar', label: 'Lugar', placeholder: 'ej.: pasillo del policlínico / oficina central' }]),
      generar: function (m, texto) {
        var a = analiza(texto);
        var extra = [{ id: 'lugar', label: 'Lugar' }];
        return {
          encabezado: '■ ACTA DE REUNIÓN DE EQUIPO',
          datos: bloqueDatos(m, extra),
          secciones: [
            sec('ASISTENTES Y ORDEN DEL DÍA', a.ideas.slice(0, 4).length ? a.ideas.slice(0, 4) : comoItems(a.demas.slice(0, 4))),
            sec('ACUERDOS', a.decisiones),
            sec('COMPROMISOS PARA LA PRÓXIMA SEMANA', a.tareas),
            sec('TRANSCRIPCIÓN COMPLETA', null, texto)
          ],
          transcripcion: texto
        };
      }
    },

    {
      clave: 'informe_clase', nombre: 'Informe de clase / conferencia', icono: '🎓',
      desc: 'Apuntes estructurados de una clase o conferencia: tema, puntos clave y conclusiones.',
      campos: CAMPOS_BASE.concat([
        { id: 'asignatura', label: 'Asignatura / evento', placeholder: 'ej.: Biología, 11no grado · o "Conferencia de salud"' },
        { id: 'docente', label: 'Docente / ponente', placeholder: 'ej.: lic. Ana Rodríguez' }
      ]),
      generar: function (m, texto) {
        var a = analiza(texto);
        var extra = [{ id: 'asignatura', label: 'Asignatura / evento' }, { id: 'docente', label: 'Docente / ponente' }];
        return {
          encabezado: '■ INFORME DE CLASE / CONFERENCIA',
          datos: bloqueDatos(m, extra),
          secciones: [
            sec('PUNTOS CLAVE EXPLICADOS', a.ideas.length ? a.ideas : comoItems(a.demas)),
            sec('DUDAS Y TAREAS QUE QUEDARON', a.tareas),
            sec('CONCLUSIONES', a.cierre.length ? a.cierre : null),
            sec('TRANSCRIPCIÓN COMPLETA', null, texto)
          ],
          transcripcion: texto
        };
      }
    },

    {
      clave: 'entrevista', nombre: 'Entrevista estructurada', icono: '🎙',
      desc: 'Entrevista con datos de ambos lados, destacado de preguntas y transcripción íntegra.',
      campos: CAMPOS_BASE.concat([
        { id: 'entrevistado', label: 'Entrevistado', placeholder: 'ej.: doña Rosa, fundadora del círculo infantil' },
        { id: 'entrevistador', label: 'Entrevistador', placeholder: 'tu nombre' }
      ]),
      generar: function (m, texto) {
        var a = analiza(texto);
        var extra = [{ id: 'entrevistado', label: 'Entrevistado' }, { id: 'entrevistador', label: 'Entrevistador' }];
        // preguntas: frases que llevan signo de interrogación o pidieron datos
        var preguntas = escoge(a.frases, /\?|cómo|cuándo|cuando|por qué|que opina|que piensa|cuánto|cuanto|dónde/i);
        return {
          encabezado: '■ ENTREVISTA ESTRUCTURADA',
          datos: bloqueDatos(m, extra),
          secciones: [
            sec('TEMA CENTRAL DE LA ENTREVISTA', a.ideas.slice(0, 3)),
            sec('PREGUNTAS Y RESPUESTAS DESTACADAS', preguntas.length ? comoItems(preguntas.slice(0, 8)) : null),
            sec('OBSERVACIONES DEL ENTREVISTADOR', a.tareas.length ? a.tareas : null),
            sec('TRANSCRIPCIÓN ÍNTEGRA', null, texto)
          ],
          transcripcion: texto
        };
      }
    },

    {
      clave: 'tareas', nombre: 'Informe de tareas y seguimiento', icono: '✅',
      desc: 'Qué se hizo, qué está pendiente y qué vence pronto — para rendir cuentas.',
      campos: CAMPOS_BASE.concat([{ id: 'periodo', label: 'Período', placeholder: 'ej.: semana del 6 al 10 de enero' }]),
      generar: function (m, texto) {
        var a = analiza(texto);
        var extra = [{ id: 'periodo', label: 'Período' }];
        return {
          encabezado: '■ INFORME DE TAREAS Y SEGUIMIENTO',
          datos: bloqueDatos(m, extra),
          secciones: [
            sec('RESUMEN DE AVANCES', a.ideas.length ? a.ideas : comoItems(a.demas.slice(0, 6))),
            sec('TAREAS EN CURSO Y RESPONSABLES', a.tareas),
            sec('PENDIENTES PARA EL PRÓXIMO PERÍODO', a.decisiones.length ? a.decisiones : null),
            sec('TRANSCRIPCIÓN COMPLETA', null, texto)
          ],
          transcripcion: texto
        };
      }
    },

    {
      clave: 'resumen', nombre: 'Resumen ejecutivo', icono: '📊',
      desc: 'Lo esencial de una reunión o lectura: antecedentes, ideas y recomendaciones.',
      campos: CAMPOS_BASE.concat([{ id: 'origen', label: 'Fuente', placeholder: 'ej.: reunión del consejo de dirección / libro X, capítulo 3' }]),
      generar: function (m, texto) {
        var a = analiza(texto);
        var extra = [{ id: 'origen', label: 'Fuente' }];
        return {
          encabezado: '■ RESUMEN EJECUTIVO',
          datos: bloqueDatos(m, extra),
          secciones: [
            sec('IDEAS PRINCIPALES', a.ideas.length ? a.ideas : comoItems(a.demas.slice(0, 6))),
            sec('DECISIONES O HALLAZGOS', a.decisiones.length ? a.decisiones : null),
            sec('CONCLUSIONES Y RECOMENDACIONES', (a.cierre.length ? a.cierre : a.tareas.length ? a.tareas : null)),
            sec('TRANSCRIPCIÓN COMPLETA', null, texto)
          ],
          transcripcion: texto
        };
      }
    },

    {
      clave: 'practica', nombre: 'Informe de práctica / laboratorio', icono: '🔬',
      desc: 'Informe estudiantil: objetivo, procedimiento observado, resultados y observaciones.',
      campos: CAMPOS_BASE.concat([
        { id: 'asignatura', label: 'Asignatura', placeholder: 'ej.: Química, 10mo grado' },
        { id: 'objetivo', label: 'Objetivo de la práctica', placeholder: 'ej.: comprobar la reacción del ácido con el mármol' }
      ]),
      generar: function (m, texto) {
        var a = analiza(texto);
        var extra = [{ id: 'asignatura', label: 'Asignatura' }, { id: 'objetivo', label: 'Objetivo de la práctica' }];
        var lineasObj = m.objetivo ? ['- ' + m.objetivo] : [];
        return {
          encabezado: '■ INFORME DE PRÁCTICA / LABORATORIO',
          datos: bloqueDatos(m, extra),
          secciones: [
            { titulo: 'OBJETIVO', lineas: lineasObj.length ? lineasObj : ['(escribe el objetivo en los metadatos o aquí)'] },
            sec('PROCEDIMIENTO OBSERVADO', a.ideas.length ? a.ideas : comoItems(a.demas)),
            sec('RESULTADOS', a.decisiones.length ? a.decisiones : null),
            sec('OBSERVACIONES Y CONCLUSIONES', (a.cierre.length ? a.cierre : null)),
            sec('TRANSCRIPCIÓN COMPLETA', null, texto)
          ],
          transcripcion: texto
        };
      }
    },

    {
      clave: 'blanco', nombre: 'Documento en blanco', icono: '📄',
      desc: 'Solo tu transcripción limpia con título y fecha — para lo que no encaja en nadie.',
      campos: CAMPOS_BASE,
      generar: function (m, texto) {
        return {
          encabezado: '■ ' + (m.titulo || 'Documento sin título').toUpperCase(),
          datos: bloqueDatos(m, null),
          secciones: [sec('TRANSCRIPCIÓN COMPLETA', null, texto)],
          transcripcion: texto
        };
      }
    }
  ];

  // ── API pública ──
  var API = {
    listar: function () { return PLANTILLAS; },
    por: function (clave) {
      for (var i = 0; i < PLANTILLAS.length; i++)
        if (PLANTILLAS[i].clave === clave) return PLANTILLAS[i];
      return PLANTILLAS[0];
    },
    /** Construye la estructura del documento. m = metadatos, texto = transcripción. */
    estructura: function (clave, m, texto) {
      var p = API.por(clave);
      var e = p.generar(m || {}, texto || '');
      e.plantilla = p.nombre;
      e.clave = p.clave;
      e.creador = CREADOR;
      // la sección de transcripción lleva el texto completo, sin viñetas
      for (var i = 0; i < e.secciones.length; i++) {
        if (e.secciones[i].titulo.indexOf('TRANSCRIPCIÓN') === 0) {
          e.secciones[i].lineas = separaParrafos(texto);
          if (!e.secciones[i].lineas.length)
            e.secciones[i].lineas = ['(transcripción vacía)'];
        }
      }
      return e;
    },
    /** Texto plano para el editor, TXT y PDF (■ marca títulos de sección). */
    texto: function (e) {
      var l = [];
      l.push(e.encabezado.replace('■ ', '').toUpperCase());
      l.push('');
      for (var i = 0; i < e.datos.length; i++) l.push(e.datos[i]);
      for (var s = 0; s < e.secciones.length; s++) {
        l.push('');
        l.push('■ ' + e.secciones[s].titulo);
        for (var j = 0; j < e.secciones[s].lineas.length; j++)
          l.push(e.secciones[s].lineas[j]);
      }
      l.push('');
      l.push('—');
      l.push(e.creador);
      return l.join('\n');
    },
    /** Versión Markdown para usuarios que trabajan en PC. */
    markdown: function (e) {
      var l = [];
      l.push('# ' + e.encabezado.replace('■ ', ''));
      l.push('');
      for (var i = 0; i < e.datos.length; i++) l.push('**' + e.datos[i].replace(': ', '**: '));
      for (var s = 0; s < e.secciones.length; s++) {
        l.push('');
        l.push('## ' + e.secciones[s].titulo);
        for (var j = 0; j < e.secciones[s].lineas.length; j++)
          l.push(e.secciones[s].lineas[j]);
      }
      l.push('');
      l.push('---');
      l.push('*' + e.creador + '*');
      return l.join('\n');
    },
    // helpers expuestos para pruebas y para la UI
    frases: frases,
    separaParrafos: separaParrafos,
    hoy: function () {
      var d = new Date(), MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
        'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
      return d.getDate() + ' de ' + MESES[d.getMonth()] + ' de ' + d.getFullYear();
    }
  };

  window.ANIA_TPL = API;
})();
