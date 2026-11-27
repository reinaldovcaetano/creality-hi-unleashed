#!/usr/bin/env python3
"""Projeto Hi: a macro G29 da Creality aceita BED=<temp> (ou B<temp>): temperatura da mesa na medição da malha.
Sem parâmetro continua igual à original (60 °C, sem esperar). Com parâmetro, espera a mesa chegar (M190) antes de medir.
Correção 27/11/2026: o Klipper lê "G29 BED=80" como BED="=80" (comando estilo G-code usa a leitura antiga);
o |int dava 0 e a mesa ficava desligada. Agora tira o "=", aceita B80 e limita a 40..110 (fora disso, 60).
Idempotente; também atualiza a versão de 13/11. Uso: macro_g29_temp.py <gcode_macro.cfg>"""
import sys
p = sys.argv[1]; s = open(p).read()
ini = s.index("[gcode_macro G29]\n"); fim = s.index("\n[", ini + 5); corpo = s[ini:fim]
if "replace('=','')" in corpo: print("já aplicado", p); sys.exit(0)
NOVO = ("  # Ajuste Hi Painel: BED=<temp> mede a malha na temperatura da mesa que vai ser usada (sem BED = 60, original)\n"
        "  # Ajuste 27/11: o Klipper le \"G29 BED=80\" como BED=\"=80\" (comando estilo G-code), e o |int dava 0 (mesa desligada).\n"
        "  # Agora tira o \"=\" e aceita tambem \"G29 B80\". Fora de 40..110 usa 60.\n"
        "  {% set raw = params.BED|default(params.B|default('60'))|string|replace('=','')|trim %}\n"
        "  {% set bed = raw|int %}\n"
        "  {% if bed < 40 or bed > 110 %}{% set bed = 60 %}{% endif %}\n"
        "  {% set pediu = params.BED is defined or params.B is defined %}\n"
        "  RESPONSE_INFO MSG=\"G29: mesa da malha {bed} C\"\n"
        "  M140 S{bed}\n")
V1 = ("  # Ajuste Hi Painel: BED=<temp> mede a malha na temperatura da mesa que vai ser usada (sem BED = 60, original)\n"
      "  {% set bed = params.BED|default(60)|int %}\n  M140 S{bed}\n")
if V1 in corpo:
    corpo = corpo.replace(V1, NOVO, 1)
else:
    corpo = corpo.replace("gcode:\n  M140 S60\n", "gcode:\n" + NOVO, 1)
ESPERA = "  BED_MESH_PROFILE LOAD=\"default\" \n  {% if pediu %}\n  M190 S{bed}\n  {% endif %}\n  BED_MESH_CALIBRATE"
if "{% if params.BED %}\n  M190 S{bed}\n  {% endif %}" in corpo:
    corpo = corpo.replace("{% if params.BED %}\n  M190 S{bed}\n  {% endif %}", "{% if pediu %}\n  M190 S{bed}\n  {% endif %}", 1)
else:
    corpo = corpo.replace("  BED_MESH_PROFILE LOAD=\"default\" \n  BED_MESH_CALIBRATE", ESPERA, 1)
assert "replace('=','')" in corpo and "{% if pediu %}" in corpo, "formato inesperado"
open(p, "w").write(s[:ini] + corpo + s[fim:]); print("ok", p)
