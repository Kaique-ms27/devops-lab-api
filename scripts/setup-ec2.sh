#!/usr/bin/env bash
# Execute NA EC2 após conectar via SSH
# Uso: bash setup-ec2.sh

set -euo pipefail

echo "==> [1/4] Atualizando pacotes do sistema..."
sudo apt-get update -y

echo "==> [2/4] Instalando dependências do Docker..."
sudo apt-get install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
| sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

echo "==> [3/4] Instalando Docker Engine e Compose plugin..."
sudo apt-get update -y
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

echo "==> [4/4] Adicionando usuário ao grupo docker..."
sudo usermod -aG docker "$USER"

echo ""
echo "======================================"
echo " Instalação concluída com sucesso!"
echo "======================================"
echo ""
echo "PRÓXIMO PASSO: saia e reconecte via SSH para aplicar o grupo docker:"
echo "  exit"
echo "  ssh -i seu-arquivo.pem ubuntu@SEU_IP"
echo ""
echo "Depois teste com:"
echo "  docker --version"
echo "  docker compose version"
echo ""
echo "Diretórios que serão usados pelo pipeline:"
echo "  Staging:    /opt/devops-lab/staging   (porta 8080)"
echo "  Production: /opt/devops-lab/production (porta 80)"
