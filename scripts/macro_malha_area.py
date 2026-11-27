#!/usr/bin/env python3
"""Projeto Hi (27/11/2026): malha adaptativa (só na área da peça) no START_PRINT.
O Klipper da Creality (09faed31) não tem BED_MESH_CALIBRATE ADAPTIVE=1, mas aceita MESH_MIN/MESH_MAX/PROBE_COUNT.
O Orca manda EXCLUDE_OBJECT_DEFINE (contorno de cada peça) ANTES do START_PRINT; a macro HI_MALHA_AREA lê
printer.exclude_object.objects, soma 10 mm de folga, limita à área da malha (10..250) e mede só ali,
no perfil "area" (a malha completa "default" continua salva para o "Usar malha salva").
Sem contornos no arquivo (ou ativo=0): mede a mesa inteira e grava, como antes.
Pontos: 1 a cada ~30 mm, de 4 a 7 por eixo (bicubic precisa de 4). Teste sem mover: HI_MALHA_AREA SIMULAR=1.
Idempotente. Uso: macro_malha_area.py <gcode_macro.cfg>"""
import sys
p = sys.argv[1]; s = open(p).read()
if "[gcode_macro HI_MALHA_AREA]" in s: print("já aplicado", p); sys.exit(0)
VELHO = "      BED_MESH_CALIBRATE\n      CXSAVE_CONFIG\n    {% endif %}\n    SET_GCODE_VARIABLE MACRO=START_PRINT VARIABLE=skip_mesh VALUE=0"
NOVO = ("      # Ajuste Projeto Hi 27/11: malha só na área da peça (HI_MALHA_AREA); sem contornos = mesa inteira, como antes\n"
        "      HI_MALHA_AREA\n    {% endif %}\n    SET_GCODE_VARIABLE MACRO=START_PRINT VARIABLE=skip_mesh VALUE=0")
assert s.count(VELHO) == 1, "START_PRINT em formato inesperado"
s = s.replace(VELHO, NOVO, 1)
MACRO = r'''

[gcode_macro HI_MALHA_AREA]
# Ajuste Projeto Hi 27/11: malha adaptativa (só onde vai imprimir). ativo=0 volta ao original (mesa inteira).
# SIMULAR=1 só mostra o que mediria, sem mover nada.
variable_ativo: 1
variable_margem: 10
variable_passo: 30
gcode:
  {% set v = printer['gcode_macro HI_MALHA_AREA'] %}
  {% set objs = printer.exclude_object.objects if printer.exclude_object is defined else [] %}
  {% set xs = [] %}{% set ys = [] %}
  {% for o in objs %}{% for pt in o.polygon|default([]) %}{% set _ = xs.append(pt[0]|float) %}{% set _ = ys.append(pt[1]|float) %}{% endfor %}{% endfor %}
  {% set lmin = printer.configfile.settings.bed_mesh.mesh_min %}
  {% set lmax = printer.configfile.settings.bed_mesh.mesh_max %}
  {% if v.ativo|int == 1 and xs|length > 0 %}
    {% set x0 = [xs|min - v.margem, lmin[0]|float]|max %}{% set x1 = [xs|max + v.margem, lmax[0]|float]|min %}
    {% set y0 = [ys|min - v.margem, lmin[1]|float]|max %}{% set y1 = [ys|max + v.margem, lmax[1]|float]|min %}
    {% if x1 - x0 < 30 %}{% set c = (x0 + x1) / 2 %}{% set x0 = [[c - 15, lmin[0]|float]|max, lmax[0]|float - 30]|min %}{% set x1 = x0 + 30 %}{% endif %}
    {% if y1 - y0 < 30 %}{% set c = (y0 + y1) / 2 %}{% set y0 = [[c - 15, lmin[1]|float]|max, lmax[1]|float - 30]|min %}{% set y1 = y0 + 30 %}{% endif %}
    {% set nx = [[((x1 - x0) / v.passo)|round(0, 'ceil')|int + 1, 4]|max, 7]|min %}
    {% set ny = [[((y1 - y0) / v.passo)|round(0, 'ceil')|int + 1, 4]|max, 7]|min %}
    {% set cmd = "BED_MESH_CALIBRATE PROFILE=area MESH_MIN=%.1f,%.1f MESH_MAX=%.1f,%.1f PROBE_COUNT=%d,%d" % (x0, y0, x1, y1, nx, ny) %}
    RESPONSE_INFO MSG="Hi: malha so na area da peca: X {'%.0f'|format(x0)}-{'%.0f'|format(x1)} Y {'%.0f'|format(y0)}-{'%.0f'|format(y1)}, {nx}x{ny} pontos ({objs|length} objeto(s))"
    {% if params.SIMULAR|default(0)|int == 0 %}
      {cmd}
    {% else %}
      RESPONSE_INFO MSG="Hi (simulacao): {cmd}"
    {% endif %}
  {% else %}
    RESPONSE_INFO MSG="Hi: malha da mesa inteira (sem contorno das pecas no arquivo)"
    {% if params.SIMULAR|default(0)|int == 0 %}
      BED_MESH_CALIBRATE
      CXSAVE_CONFIG
    {% endif %}
  {% endif %}
'''
s = s.rstrip("\n") + MACRO
open(p, "w").write(s); print("ok", p)
