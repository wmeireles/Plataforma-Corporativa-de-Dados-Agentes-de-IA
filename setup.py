#!/usr/bin/env python3
"""
Script de setup para a Plataforma de Dados + Agentes de IA
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Executa comando e trata erros"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} - Concluído")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Erro: {e.stderr}")
        return None

def main():
    print("🚀 Configurando Plataforma de Dados + Agentes de IA")
    print("=" * 50)
    
    # Verificar Python
    python_version = sys.version_info
    if python_version.major < 3 or python_version.minor < 9:
        print("❌ Python 3.9+ é necessário")
        sys.exit(1)
    
    print(f"✅ Python {python_version.major}.{python_version.minor} detectado")
    
    # Criar ambiente virtual
    if not os.path.exists("venv"):
        run_command("python -m venv venv", "Criando ambiente virtual")
    
    # Ativar ambiente virtual e instalar dependências
    if os.name == 'nt':  # Windows
        activate_cmd = "venv\\Scripts\\activate && pip install -r requirements.txt"
    else:  # Linux/Mac
        activate_cmd = "source venv/bin/activate && pip install -r requirements.txt"
    
    run_command(activate_cmd, "Instalando dependências")
    
    # Verificar AWS CLI
    aws_check = run_command("aws --version", "Verificando AWS CLI")
    if not aws_check:
        print("⚠️  AWS CLI não encontrado. Instale: https://aws.amazon.com/cli/")
    
    # Verificar Terraform
    tf_check = run_command("terraform --version", "Verificando Terraform")
    if not tf_check:
        print("⚠️  Terraform não encontrado. Instale: https://terraform.io/downloads")
    
    # Verificar Docker
    docker_check = run_command("docker --version", "Verificando Docker")
    if not docker_check:
        print("⚠️  Docker não encontrado. Instale: https://docker.com/get-started")
    
    print("\n🎉 Setup concluído!")
    print("\n📋 Próximos passos:")
    print("1. Configure AWS CLI: aws configure")
    print("2. Execute a API: uvicorn main:app --reload")
    print("3. Acesse: http://localhost:8000/docs")

if __name__ == "__main__":
    main()