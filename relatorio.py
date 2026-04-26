"""
relatorio.py - Módulo de geração de relatórios
Gera relatório automático de disponibilidade em arquivo de texto.
"""

import os
import logging
from datetime import datetime
from alertas import get_historico

logger = logging.getLogger("monitor.relatorio")
LOG_DIR = os.getenv("LOG_DIR", "/app/logs")


def gerar_relatorio(estatisticas: dict, nomes: dict, num_ciclos: int):
    agora = datetime.now()
    nome_arquivo = f"relatorio_{agora.strftime('%Y%m%d_%H%M%S')}.txt"
    caminho = os.path.join(LOG_DIR, nome_arquivo)

    linhas = []
    linhas.append("=" * 60)
    linhas.append("  RELATÓRIO DE MONITORAMENTO DE CONECTIVIDADE")
    linhas.append("  TCC - Redes de Telecomunicações")
    linhas.append("=" * 60)
    linhas.append(f"  Gerado em: {agora.strftime('%d/%m/%Y às %H:%M:%S')}")
    linhas.append(f"  Total de ciclos executados: {num_ciclos}")
    linhas.append("")
    linhas.append("─" * 60)
    linhas.append("  DISPONIBILIDADE POR HOST")
    linhas.append("─" * 60)
    linhas.append(f"  {'HOST':<14} {'IP':<16} {'UPTIME':>8} {'LAT.MÉD':>10} {'FALHAS':>8}")
    linhas.append("  " + "-" * 56)

    for ip, stats in estatisticas.items():
        nome = nomes.get(ip, ip)
        total = stats["total"]
        if total == 0:
            continue
        uptime = (stats["ok"] / total) * 100
        lat = (
            sum(stats["latencias"]) / len(stats["latencias"])
            if stats["latencias"] else 0
        )
        linhas.append(
            f"  {nome:<14} {ip:<16} {uptime:>7.2f}% {lat:>9.2f}ms {stats['falhas']:>8}"
        )

    eventos = get_historico()
    linhas.append("")
    linhas.append("─" * 60)
    linhas.append(f"  HISTÓRICO DE EVENTOS ({len(eventos)} evento(s))")
    linhas.append("─" * 60)

    if not eventos:
        linhas.append("  Nenhuma mudança de estado detectada.")
    else:
        for ev in eventos:
            linha = (
                f"  [{ev['timestamp']}] {ev['host']} ({ev['ip']}): "
                f"{ev['status_anterior']} → {ev['status_atual']}"
            )
            linhas.append(linha)

    linhas.append("")
    linhas.append("=" * 60)
    linhas.append("  FIM DO RELATÓRIO")
    linhas.append("=" * 60)

    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))

    logger.info(f"  📄 Relatório gerado: {nome_arquivo}")
    return caminho
