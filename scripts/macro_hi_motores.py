#!/usr/bin/env python3
"""Projeto Hi (27/11/2026): no gcode_macro.cfg, liga o modulo [hi_motores] (extras/hi_motores.py),
cria a macro HI_RECUPERAR_MOTORES e poe HI_CHECA_MOTORES no comeco do START_PRINT (antes do home).
Idempotente. Uso: macro_hi_motores.py <gcode_macro.cfg>"""
import sys
p = sys.argv[1]; s = open(p).read()
if "[gcode_macro HI_RECUPERAR_MOTORES]" in s: print("ja aplicado", p); sys.exit(0)
VELHO = "gcode:\n  Rmode_exit\n  BOX_ERROR_CLEAR\n  BOX_START_PRINT\n"
ini = s.index("[gcode_macro START_PRINT]"); fim = s.index("\n[", ini + 5)
corpo = s[ini:fim]
assert corpo.count(VELHO) == 1, "START_PRINT em formato inesperado"
corpo = corpo.replace(VELHO, "gcode:\n  # Ajuste 27/11: motor X/Y em protecao (key789) faz o home falhar (key22); confere antes e para com aviso claro\n  HI_CHECA_MOTORES\n  Rmode_exit\n  BOX_ERROR_CLEAR\n  BOX_START_PRINT\n", 1)
s = s[:ini] + corpo + s[fim:]
s = s.rstrip("\n") + '''

[hi_motores]
# Ajuste 27/11: modulo do Projeto Hi (klippy/extras/hi_motores.py): comando HI_CHECA_MOTORES

[gcode_macro HI_RECUPERAR_MOTORES]
description: Hi: reinicia as placas dos motores X e Y e o Klipper (tira a protecao key789). Nada se move.
gcode:
  {% if printer.print_stats.state|lower in ["printing", "paused"] %}
    {action_raise_error("Hi: nao da para recuperar os motores durante a impressao")}
  {% endif %}
  RESPONSE_INFO MSG="Hi: reiniciando as placas dos motores X e Y e o Klipper (nada se move)"
  MOTOR_REBOOT NUM=1
  MOTOR_REBOOT NUM=2
  G4 P3000
  FIRMWARE_RESTART
'''
open(p, "w").write(s); print("ok", p)
