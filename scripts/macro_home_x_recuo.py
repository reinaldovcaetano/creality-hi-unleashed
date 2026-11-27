#!/usr/bin/env python3
"""Projeto Hi (27/11/2026, pedido do usuário): antes de TODA referência do X, sair 10 mm para o lado do corte.
Motivo: com a impressora parada, alguém empurra a cabeça até a lateral esquerda (lado da referência). No G28 X o
motor tenta andar contra a lateral, não consegue, entra em proteção (key789, erro de rastreamento) e a referência
falha com key22 "No trigger on x after full movement"; a proteção fica no motor até reiniciar a placa dele.
A Creality só recuava quando já sabia a posição (x_ready=1 e X<10); o recuo foi desligado em 10/11.
Agora: limpa o código de erro do motor X (MOTOR_CLEAR_ERR_WARN_CODE NUM=1 DATA=5) e anda +10 mm a 20 mm/s
(FORCE_MOVE, sem precisar de referência) antes do G28 X. Idempotente. Uso: macro_home_x_recuo.py <sensorless.cfg>"""
import sys
p = sys.argv[1]; s = open(p).read()
ini = s.index("[gcode_macro _HOME_X]\n"); fim = s.index("\n[", ini + 5); corpo = s[ini:fim]
if "MOTOR_CLEAR_ERR_WARN_CODE NUM=1" in corpo: print("já aplicado", p); sys.exit(0)
VELHO = "  # Home\n  G28 X\n"
assert corpo.count(VELHO) == 1, "_HOME_X em formato inesperado"
NOVO = ("  # Ajuste 27/11 (pedido do usuario): SEMPRE sai 10 mm para o lado do corte antes da referencia.\n"
        "  # A cabeca pode ter sido empurrada ate a lateral esquerda com a impressora parada; ai o motor\n"
        "  # tenta andar contra a lateral, entra em protecao (key789) e a referencia falha (key22).\n"
        "  MOTOR_CLEAR_ERR_WARN_CODE NUM=1 DATA=5\n"
        "  FORCE_MOVE STEPPER=stepper_x DISTANCE=10 VELOCITY=20\n"
        "  # Home\n  G28 X\n")
corpo = corpo.replace(VELHO, NOVO, 1)
open(p, "w").write(s[:ini] + corpo + s[fim:]); print("ok", p)
