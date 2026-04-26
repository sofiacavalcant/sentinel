"""
=============================================================
TCC - Monitoramento Ativo de Conectividade em Redes de Telecom
Autor: Sofia Cavalcante
Descrição: Script principal de monitoramento contínuo de hosts
           em uma rede de telecomunicações simulada via Docker.
=============================================================
"""

import os
import time
import socket
import subprocess
import logging
from datetime import datetime
from alertas import verificar_e_alertar
from relatorio import gerar_relatorio

# CONFIGURAÇÕES
INTERVALO = int(os.getenv("INTERVALO_VERIFICACAO", 10))
HOSTS_STR = os.getenv("HOSTS_ALVO", "192.168.10.11,192.168.10.12,192.168.10.13,192.168.10.20")
HOSTS = [h.strip() for h in HOSTS_STR.split(",")]

NOMES_HOSTS = {
    "192.168.10.11": "HOST-1",
    "192.168.10.12": "HOST-2",
    "192.168.10.13": "HOST-3",
    "192.168.10.20": "SERVIDOR",
}

LOG_DIR = os.getenv("LOG_DIR", "/app/logs")
LOG_FILE = os.path.join(LOG_DIR, "conectividade.log")
os.makedirs(LOG_DIR, exist_ok=True)

# CONFIGURAÇÃO DE LOG
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("monitor")

# HISTÓRICO DE ESTADOS
estado_anterior = {host: None for host in HOSTS}
estatisticas = {
    host: {"total": 0, "ok": 0, "falhas": 0, "latencias": []}
    for host in HOSTS
}


def ping_host(ip: str, tentativas: int = 3) -> dict:
    resultado = {
        "ip": ip,
        "nome": NOMES_HOSTS.get(ip, ip),
        "status": "OFFLINE",
        "latencia_ms": None,
        "perda_pacotes": 100.0,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    try:
        cmd = ["ping", "-c", str(tentativas), "-W", "2", ip]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        saida = proc.stdout
        if proc.returncode == 0:
            resultado["status"] = "ONLINE"
            for linha in saida.splitlines():
                if "min/avg/max" in linha or "rtt" in linha:
                    partes = linha.split("=")[-1].strip().split("/")
                    if len(partes) >= 2:
                        resultado["latencia_ms"] = float(partes[1])
                if "packet loss" in linha:
                    perda = linha.split("%")[0].split()[-1]
                    resultado["perda_pacotes"] = float(perda)
    except subprocess.TimeoutExpired:
        logger.warning(f"Timeout ao tentar ping em {ip}")
    except Exception as e:
        logger.error(f"Erro ao pingar {ip}: {e}")
    return resultado


def verificar_porta(ip: str, porta: int = 80, timeout: int = 2) -> bool:
    try:
        with socket.create_connection((ip, porta), timeout=timeout):
            return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False


def ciclo_monitoramento():
    logger.info("=" * 55)
    logger.info(f">>> INICIANDO CICLO DE MONITORAMENTO")
    logger.info(f"    Hosts monitorados: {len(HOSTS)}")
    logger.info(f"    Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 55)

    resultados = []
    for host in HOSTS:
        resultado = ping_host(host)
        resultados.append(resultado)

        estatisticas[host]["total"] += 1
        if resultado["status"] == "ONLINE":
            estatisticas[host]["ok"] += 1
            if resultado["latencia_ms"]:
                estatisticas[host]["latencias"].append(resultado["latencia_ms"])
        else:
            estatisticas[host]["falhas"] += 1

        nome = resultado["nome"]
        status = resultado["status"]
        lat = f"{resultado['latencia_ms']:.2f}ms" if resultado["latencia_ms"] else "N/A"

        if status == "ONLINE":
            logger.info(f"  ✔  {nome:<12} ({host})  |  Latência: {lat}  |  Perda: {resultado['perda_pacotes']}%")
        else:
            logger.warning(f"  ✘  {nome:<12} ({host})  |  STATUS: OFFLINE")

        if estado_anterior[host] is not None and estado_anterior[host] != status:
            verificar_e_alertar(nome, host, status, estado_anterior[host])

        estado_anterior[host] = status

    return resultados


def exibir_resumo():
    logger.info("\n" + "─" * 55)
    logger.info("  RESUMO DE DISPONIBILIDADE ACUMULADA")
    logger.info("─" * 55)
    for host, stats in estatisticas.items():
        nome = NOMES_HOSTS.get(host, host)
        total = stats["total"]
        if total == 0:
            continue
        uptime = (stats["ok"] / total) * 100
        lat_media = (
            sum(stats["latencias"]) / len(stats["latencias"])
            if stats["latencias"] else 0
        )
        logger.info(
            f"  {nome:<12} | Uptime: {uptime:6.2f}% | "
            f"Latência Média: {lat_media:.2f}ms | "
            f"Falhas: {stats['falhas']}"
        )
    logger.info("─" * 55 + "\n")


if __name__ == "__main__":
    logger.info("╔══════════════════════════════════════════════════╗")
    logger.info("║   SISTEMA DE MONITORAMENTO DE REDES              ║")
    logger.info("║   Monitoramento Ativo de Conectividade           ║")
    logger.info("╚══════════════════════════════════════════════════╝\n")
    logger.info(f"Hosts configurados: {', '.join(HOSTS)}")
    logger.info(f"Intervalo de verificação: {INTERVALO}s\n")

    ciclo_num = 0
    try:
        while True:
            ciclo_num += 1
            logger.info(f"\n[CICLO #{ciclo_num}]")
            resultados = ciclo_monitoramento()
            if ciclo_num % 6 == 0:
                exibir_resumo()
                gerar_relatorio(estatisticas, NOMES_HOSTS, ciclo_num)
            logger.info(f"\n  Próxima verificação em {INTERVALO} segundos...\n")
            time.sleep(INTERVALO)
    except KeyboardInterrupt:
        logger.info("\n[!] Monitoramento encerrado pelo usuário.")
        exibir_resumo()
        gerar_relatorio(estatisticas, NOMES_HOSTS, ciclo_num)
