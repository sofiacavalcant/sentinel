# 🖧 TCC — Monitoramento Ativo de Redes de Telecomunicações

> Aplicação de Scripts em Python para Monitoramento Ativo e Automação
> da Verificação de Conectividade em Redes de Telecomunicações

---

## 📁 Estrutura do Projeto

```
sentinel/
├── docker-compose.yml       # Topologia da rede simulada
├── hosts/
│   └── Dockerfile           # Imagem dos hosts simulados
├── monitor/
│   ├── Dockerfile           # Imagem do container monitor
│   ├── monitor.py           # Script principal de monitoramento
│   ├── alertas.py           # Módulo de alertas e eventos
│   └── relatorio.py         # Módulo de geração de relatórios
└── logs/                    # Gerado automaticamente
    ├── conectividade.log    # Log em tempo real
    └── relatorio_*.txt      # Relatórios automáticos
```

---

## 🌐 Topologia da Rede Simulada

```
Rede: 192.168.10.0/24

  [HOST-1]        [HOST-2]        [HOST-3]
192.168.10.11  192.168.10.12  192.168.10.13
       \              |              /
        \             |             /
         \____________|____________/
                      |
                [SERVIDOR]         [MONITOR]
             192.168.10.20      192.168.10.100
```

---

## ⚙️ Pré-requisitos

- [Docker](https://docs.docker.com/get-docker/) instalado
- Python 3.x instalado

---

## 🚀 Como Executar no LabEx Playground

### 1. Crie a estrutura e os arquivos

```bash
mkdir -p sentinel/monitor sentinel/hosts sentinel/logs
cd sentinel
# cole os arquivos conforme estrutura acima
```

### 2. Suba os containers dos hosts

```bash
docker network create --driver bridge --subnet 192.168.10.0/24 rede_telecom
docker build -t hosts_img ./hosts
docker run -d --name host1 --network rede_telecom --ip 192.168.10.11 hosts_img
docker run -d --name host2 --network rede_telecom --ip 192.168.10.12 hosts_img
docker run -d --name host3 --network rede_telecom --ip 192.168.10.13 hosts_img
docker run -d --name servidor --network rede_telecom --ip 192.168.10.20 hosts_img
```

### 3. Rode o monitor

```bash
cd monitor
mkdir -p logs
LOG_DIR=./logs HOSTS_ALVO=192.168.10.11,192.168.10.12,192.168.10.13,192.168.10.20 python3 monitor.py
```

### 4. Simule uma falha (em outro terminal)

```bash
docker pause host2
# O monitor detectará e registrará o alerta:
# ⚠️  ALERTA CRÍTICO: Host 'HOST-2' ficou OFFLINE!

docker unpause host2
# ✅  RECUPERAÇÃO DETECTADA: Host 'HOST-2' voltou a ficar ONLINE!
```

---

## 📊 Logs e Relatórios

```bash
# Ver log em tempo real
cat logs/conectividade.log

# Ver relatório gerado
cat logs/relatorio_*.txt
```

---

## 🔧 Variáveis de Ambiente

| Variável               | Padrão | Descrição                        |
|------------------------|--------|----------------------------------|
| INTERVALO_VERIFICACAO  | 10     | Segundos entre cada ciclo        |
| HOSTS_ALVO             | (IPs)  | Lista de hosts a monitorar       |
| LOG_DIR                | ./logs | Pasta onde salvar os logs        |

---

## 📚 Tecnologias Utilizadas

| Tecnologia     | Finalidade                          |
|----------------|-------------------------------------|
| Python 3       | Linguagem principal dos scripts     |
| Docker         | Simulação dos hosts de rede         |
| subprocess     | Execução de comandos ping           |
| socket         | Verificação de portas TCP           |
| logging        | Registro estruturado de eventos     |

---

## 👩‍💻 Autor

**Sofia Cavalcante** — Trabalho de Conclusão de Curso
