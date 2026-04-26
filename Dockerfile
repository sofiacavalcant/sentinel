FROM jenkins/jenkins
USER root
WORKDIR /app
COPY monitor.py alertas.py relatorio.py ./
CMD ["python3", "monitor.py"]
