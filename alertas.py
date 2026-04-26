"""
alertas.py - Módulo de alertas do sistema de monitoramento
Detecta mudanças de estado e registra eventos críticos.
"""

import logging
from datetime import datetime

logger = logging.getLogger("monitor.alertas")
historico_eventos = []


def verificar_e_alertar(nome: str, ip: str, status_atual: str, status_anterior: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    evento = {
        "timestamp": timestamp,
        "host": nome,
        "ip": ip,
        "status_anterior": status_anterior,
        "status_atual": status_atual,
    }
    historico_eventos.append(evento)

    if status_atual == "OFFLINE" and status_anterior == "ONLINE":
        logger.critical(
            f"\n  ⚠️  ALERTA CRÍTICO  ⚠️"
            f"\n  Host '{nome}' ({ip}) ficou OFFLINE!"
            f"\n  Horário: {timestamp}\n"
        )
    elif status_atual == "ONLINE" and status_anterior == "OFFLINE":
        logger.info(
            f"\n  ✅  RECUPERAÇÃO DETECTADA"
            f"\n  Host '{nome}' ({ip}) voltou a ficar ONLINE!"
            f"\n  Horário: {timestamp}\n"
        )


def get_historico():
    return historico_eventos
