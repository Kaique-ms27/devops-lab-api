# DevOps Lab API — Pipeline CI/CD com GitHub Actions

API REST em Flask com pipeline completo de integração e entrega contínua. Deploy automático em **staging** e deploy com aprovação manual em **produção**, usando GitHub Actions, Docker e AWS EC2.

**Autor:** [Seu Nome]  
**Instituição:** SENAI — 1.23 Armando de Arruda Pereira  
**Disciplina:** TI Cloud — LAB9 (Mai/2026)

---

## Arquitetura do Pipeline

```
┌──────────────┐  push develop   ┌───────────────────────┐
│  Branch:     │ ──────────────► │   GitHub Actions       │
│  develop     │                 │   test → build → push  │
└──────────────┘                 └──────────┬────────────┘
                                            │ deploy automático
                                            ▼
┌──────────────┐  push main      ┌───────────────────────┐    ┌──────────────┐
│  Branch:     │ ──────────────► │   GitHub Actions       │───►│  Aprovação   │
│  main        │                 │   test → build → push  │    │  (manual)    │
└──────────────┘                 └──────────┬────────────┘    └──────┬───────┘
                                            │                         │ aprovado
                                            ▼                         ▼
                                   ┌──────────────────────────────────────┐
                                   │   EC2 (AWS Ubuntu 24.04)             │
                                   │   :8080 → staging  (devops-lab)      │
                                   │   :80   → production (devops-lab)    │
                                   └──────────────────────────────────────┘
```

---

## Fluxo de Deploy

| Branch    | Ambiente GitHub | Trigger do Deploy     | Porta |
|-----------|-----------------|-----------------------|-------|
| `develop` | `staging`       | Automático (no push)  | 8080  |
| `main`    | `production`    | Após aprovação manual | 80    |

---

## Endpoints da API

| Rota      | Descrição                          |
|-----------|------------------------------------|
| `GET /`   | Status, versão e timestamp         |
| `GET /health` | Health check do serviço        |
| `GET /info`   | Informações completas da API   |

---

## Stack Técnica

- **Python 3.12** + Flask + Gunicorn
- **Docker** / Docker Compose
- **GitHub Actions** com Environments
- **GHCR** (GitHub Container Registry)
- **AWS EC2** (Ubuntu)

---

## Estrutura do Repositório

```
├── .github/
│   └── workflows/
│       └── cicd.yml              ← Pipeline CI/CD completo
├── infra/
│   ├── staging/
│   │   └── docker-compose.yml
│   └── production/
│       └── docker-compose.yml
├── scripts/
│   └── setup-ec2.sh              ← Instala Docker na EC2
├── tests/
│   └── test_app.py
├── app.py
├── Dockerfile
├── requirements.txt
└── pytest.ini
```

---

## Como Rodar o Projeto (Passo a Passo)

### 1. Rodar localmente (para testar antes do push)

```bash
# Instalar dependências
pip install -r requirements.txt

# Rodar os testes
pytest tests/ -v

# Rodar a API direto
python app.py

# Ou via Docker
docker build -t devops-lab-api:local .
docker run -p 8080:8080 devops-lab-api:local
```

Acesse: `http://localhost:8080`

---

### 2. Criar o repositório no GitHub

1. Crie um repositório **público** no GitHub (ex: `devops-lab-api`)
2. Clone localmente e copie todos os arquivos do projeto para dentro
3. Faça o primeiro push:

```bash
git init
git remote add origin https://github.com/SEU_USUARIO/devops-lab-api.git
git checkout -b develop
git add .
git commit -m "feat: projeto inicial"
git push -u origin develop
```

---

### 3. Configurar a EC2 na AWS

#### 3.1 — Criar par de chaves (.pem)
- AWS Console → EC2 → **Key Pairs** → **Create key pair**
- Nome: `devops-lab-key` | Tipo: RSA | Formato: .pem
- Salve o arquivo `.pem` — você usará no GitHub Secrets

#### 3.2 — Criar Security Group
- EC2 → **Security Groups** → **Create security group**
- Nome: `devops-lab-sg`
- Inbound rules:

| Tipo       | Porta | Origem    | Finalidade      |
|------------|-------|-----------|-----------------|
| SSH        | 22    | 0.0.0.0/0 | Acesso SSH      |
| Custom TCP | 8080  | 0.0.0.0/0 | Staging         |
| HTTP       | 80    | 0.0.0.0/0 | Production      |

#### 3.3 — Criar instância EC2
- EC2 → **Launch instances**
- AMI: **Ubuntu Server 22.04 LTS**
- Tipo: `t2.micro` (Free Tier)
- Key pair: `devops-lab-key`
- Security group: `devops-lab-sg`
- Anote o **IPv4 público** (ex: `18.230.x.x`)

#### 3.4 — Instalar Docker na EC2

Conecte via SSH:
```bash
ssh -i "devops-lab-key.pem" ubuntu@SEU_IP
```

Execute o script de setup:
```bash
bash <(curl -fsSL https://raw.githubusercontent.com/SEU_USUARIO/devops-lab-api/main/scripts/setup-ec2.sh)
```

Ou copie e cole manualmente o conteúdo de `scripts/setup-ec2.sh`. Após a instalação, saia e reconecte para aplicar o grupo docker.

---

### 4. Configurar Environments no GitHub

Acesse: **Settings → Environments** no seu repositório.

#### Environment `staging`
- Clique em **New environment** → nome: `staging`
- **Não** marque "Required reviewers" (deploy automático)
- Adicione os 3 secrets:

| Secret          | Valor                         |
|-----------------|-------------------------------|
| `EC2_HOST`      | IPv4 público da EC2 (só o IP) |
| `EC2_USERNAME`  | `ubuntu`                      |
| `EC2_SSH_KEY`   | Conteúdo completo do `.pem`   |

#### Environment `production`
- Clique em **New environment** → nome: `production`
- Marque **Required reviewers** → adicione seu usuário
- Adicione os **mesmos 3 secrets** com os mesmos valores

> Os dois environments apontam para a mesma EC2. O que muda é a porta e o gate de aprovação.

---

### 5. Tornar o pacote GHCR público

Após o primeiro push que gera a imagem:
1. GitHub → seu perfil → **Packages**
2. Clique no pacote `devops-lab-api`
3. **Package settings** → **Change visibility** → **Public**

---

### 6. Disparar o pipeline

#### Deploy em Staging (branch develop)
```bash
git checkout develop
git commit --allow-empty -m "ci: testar pipeline staging"
git push origin develop
```

- Acompanhe em **Actions** → workflow → job **Deploy — Staging**
- Acesse: `http://SEU_IP:8080`

#### Deploy em Production (branch main)
```bash
git checkout main
git merge develop
git push origin main
```

- Actions mostrará o job **Deploy — Production** aguardando aprovação
- Acesse **Deployments** no repositório e clique em **Review deployments** → **Approve**
- Acesse: `http://SEU_IP` (porta 80)

---

## Variáveis do Workflow

Definidas globalmente em `cicd.yml`:

| Variável         | Valor             |
|------------------|-------------------|
| `IMAGE_NAME`     | `devops-lab-api`  |
| `REGISTRY`       | `ghcr.io`         |
| `PYTHON_VERSION` | `3.12`            |

---

## Solução de Problemas Comuns

| Erro                          | Causa provável                       | Solução                                     |
|-------------------------------|--------------------------------------|---------------------------------------------|
| `ssh: no key found`           | EC2_SSH_KEY incompleta               | Cole o .pem inteiro, incluindo BEGIN e END  |
| `no such host`                | EC2_HOST com `http://`               | Coloque só o IP, sem protocolo              |
| `Connection timed out`        | Porta 22 fechada no Security Group   | Adicione regra SSH no SG                    |
| `Permission denied`           | Usuário errado ou .pem incorreto     | Confirme `ubuntu` e o arquivo .pem correto  |
| `docker: pull access denied`  | Pacote GHCR privado                  | Torne o pacote público no GitHub            |
