# waveloader

> **Aplicação Desktop Moderna para Download de Vídeos no Windows**  
> *Os teus vídeos. À tua maneira.*

waveloader é uma aplicação desktop nativa desenvolvida em **Python 3.12** e **PySide6 (Qt 6)**, projetada para a análise e transferência de vídeos a partir do **YouTube**, **TikTok** e **Instagram**. Combina a sofisticação visual de uma landing page moderna (com tema escuro refinado e contrastes cirúrgicos) com a robustez e desempenho de uma aplicação de computador instalável no Windows.

---

## 📸 Identidade Visual e Interface

A interface foi concebida segundo especificações de design minimalista de alto nível:
- **Tema Escuro Nativo**:
  - Fundo principal: `#080808` (Preto profundo)
  - Fundo dos painéis: `#0D0D0F` (Preto acinzentado)
  - Superfícies secundárias: `#1A1A1D` (Cinzento escuro)
  - Bordas: `#242428` (Cinzento discreto)
  - Texto principal: `#E5E5E7` (Branco suave)
  - Texto secundário: `#8A8A93` (Cinzento)
  - Acentos de interação: Azul `#60A5FA`, Verde `#46A880`, Vermelho `#D9534F`, Roxo `#B695D6`, Dourado `#D6AE62`
- **Layout Centralizado**: Hero banner imersivo, card de interação com cantos arredondados, seletor de plataforma com deteção em tempo real e visualização prévia assíncrona com thumbnail e metadados.

---

## 🚀 Funcionalidades Principais

1. **Deteção e Validação Inteligente**:
   - Identificação automática e manual de plataformas suportadas: **YouTube**, **TikTok** e **Instagram**.
   - Validação de formato de URLs e filtragem de links maliciosos ou inválidos.
2. **Análise de Vídeo em Segundo Plano (yt-dlp)**:
   - Extração não-bloqueante via `QThread` de:
     - Título e criador/canal.
     - Miniatura de alta definição (renderizada com bordas arredondadas e suavização).
     - Duração exata do vídeo.
     - Resolução original nativa e taxa de fotogramas (FPS) original.
     - Consulta de todos os fluxos de qualidade disponibilizados pela fonte.
3. **Configurações Precisas de Exportação**:
   - **Resoluções**: Suporte para 4K (2160p), 2K (1440p), 1080p (Full HD), 720p (HD), 480p e 360p, com identificação clara das resoluções nativas e avisos caso uma opção superior seja solicitada.
   - **Taxa de Fotogramas (FPS)**: Suporte para 60 FPS e 30 FPS, identificando se 60 FPS é nativo da origem ou se requer interpolação/recodificação FFmpeg.
   - **Formato Final**: MP4 padronizado (codecs de alta compatibilidade: **H.264** para vídeo e **AAC** para áudio).
   - **Nome Personalizado**: Campo opcional de renomeação com sanitização automática contra caracteres proibidos no Windows (`< > : " / \ | ? *`) e prevenção de nomes reservados de sistema (`CON`, `PRN`, etc.).
4. **Seleção Nativa da Pasta de Destino**:
   - Integração com `QFileDialog.getExistingDirectory()`.
   - Apresentação do caminho completo e cálculo em tempo real do espaço livre em disco.
   - Verificação rigorosa de permissões de escrita e prevenção de substituições acidentais com nomenclatura incremental automática (`ficheiro (1).mp4`).
   - Persistência da última pasta selecionada em base de dados local SQLite.
5. **Transferência e Conversão em Tempo Real**:
   - Barra de progresso real conectada aos callbacks do `yt-dlp`.
   - Apresentação de percentagem, velocidade instantânea de transferência (ex: `6.4 MB/s`), tamanho transferido/total (ex: `45.2 MB / 80.0 MB`) e tempo restante estimado (ETA).
   - Estados visuais detalhados: *A validar link*, *A analisar vídeo*, *A preparar download*, *A descarregar*, *A combinar áudio e vídeo*, *A verificar ficheiro*, *Concluído com sucesso*.
   - Botão **Cancelar** funcional que interrompe imediatamente o processo e elimina ficheiros parciais residuais (`.part`, `.ytdl`).
   - Ações imediatas após a conclusão: **Reproduzir vídeo** no leitor predefinido do sistema, **Abrir pasta de destino** no Explorador de Ficheiros do Windows (com o ficheiro selecionado) e **Descarregar outro vídeo**.
6. **Histórico Local e Definições (SQLite)**:
   - Armazenamento estruturado de downloads anteriores na base de dados `%APPDATA%\waveloader\waveloader.db`.
   - Diálogo modal para consulta de histórico, abertura direta de ficheiros e configuração de preferências predefinidas (resolução padrão, pasta padrão, abertura automática da pasta).

---

## 🛠️ Tecnologias Utilizadas

| Tecnologia | Finalidade |
|---|---|
| **Python 3.12+** | Linguagem principal do ecossistema da aplicação |
| **PySide6 (Qt 6.12)** | Framework gráfica oficial de componentes e widgets nativos |
| **Qt Style Sheets (QSS)** | Estilização avançada com tema escuro e paleta restrita |
| **yt-dlp** | Análise e transferência de áudio/vídeo através de API Python |
| **FFmpeg 9.0+** | Multiplexagem de fluxos áudio/vídeo e transcodificação para MP4 (H.264/AAC) |
| **SQLite 3** | Armazenamento de definições do utilizador e histórico de transferências |
| **PyInstaller 6** | Empacotamento para executável Windows (`waveloader.exe`, sem consola) |
| **Inno Setup 6** | Criador do instalador executável Windows com assistente de instalação e atalhos |
| **pytest 9** | Suite de testes automatizados com cobertura unitária e de integração |

---

## 📁 Estrutura do Projeto

```
waveloader/
├── main.py                     # Ponto de entrada da aplicação desktop
├── requirements.txt           # Dependências de execução
├── requirements-dev.txt       # Dependências de desenvolvimento e empacotamento
├── waveloader.spec            # Especificação PyInstaller para build do waveloader.exe
├── README.md                  # Documentação completa do projeto
│
├── app/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py        # Configurações globais, paleta de cores e constantes
│   ├── database/
│   │   ├── __init__.py
│   │   ├── database.py        # Gestor SQLite thread-safe
│   │   └── settings_repository.py # Repositório de definições
│   ├── models/
│   │   ├── __init__.py
│   │   ├── video_info.py      # Dataclass de metadados do vídeo
│   │   ├── download_options.py# Dataclass de opções de download
│   │   └── download_status.py # Estados e métricas em tempo real
│   ├── services/
│   │   ├── __init__.py
│   │   ├── platform_detector.py # Deteção por regex e validação de URLs
│   │   ├── video_analyzer.py  # Análise via yt-dlp e extração de formatos
│   │   ├── download_manager.py # Coordenação de downloads, hooks e cancelamento
│   │   ├── ffmpeg_service.py  # Processamento e remux via subprocess
│   │   └── file_service.py    # Gestão de ficheiros, caminhos e Explorer
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── logger.py          # Logging estruturado em consola e ficheiro
│   │   ├── path_utils.py      # Sanitização para Windows e pesquisa de FFmpeg
│   │   └── validators.py      # Validadores de URLs e diretórios
│   ├── workers/
│   │   ├── __init__.py
│   │   ├── analysis_worker.py # QThread para análise não bloqueante
│   │   └── download_worker.py # QThread para transferência e multiplexagem
│   └── ui/
│       ├── __init__.py
│       ├── main_window.py     # Janela principal (Landing Page Layout)
│       ├── components/
│       │   ├── __init__.py
│       │   ├── header.py      # Cabeçalho com logótipo e atalho de definições
│       │   ├── platform_selector.py # Seletor de plataformas com pills
│       │   ├── video_url_input.py   # Campo de URL, botão Colar e Analisar
│       │   ├── video_preview.py     # Card de miniatura e metadados
│       │   ├── download_settings.py # Seletores de Resolução, FPS e Nome
│       │   ├── folder_selector.py   # Seletor de pasta nativo e espaço livre
│       │   ├── download_progress.py # Barra de progresso e ações pós-download
│       │   └── status_message.py    # Banners de feedback e mensagens de erro
│       └── dialogs/
│           ├── __init__.py
│           ├── settings_dialog.py   # Diálogo de definições e histórico
│           └── error_dialog.py      # Alertas modais estilizados
│
├── resources/
│   ├── icons/                 # Ícones SVG e ícone de aplicação multi-resolução (.ico)
│   │   ├── app.ico
│   │   ├── app.png
│   │   ├── logo.svg
│   │   ├── youtube.svg
│   │   ├── tiktok.svg
│   │   ├── instagram.svg
│   │   ├── folder.svg
│   │   ├── check.svg
│   │   ├── alert.svg
│   │   └── settings.svg
│   └── styles/
│       └── dark_theme.qss     # Folha de estilos centralizada Qt
│
├── installer/
│   └── waveloader_installer.iss # Script do instalador Inno Setup
│
└── tests/
    ├── __init__.py
    ├── conftest.py            # Fixtures de teste PySide6 offscreen
    ├── test_validators.py     # Testes de validação de URLs e ficheiros
    ├── test_platform_detector.py # Testes de deteção de plataformas
    ├── test_path_utils.py     # Testes de caminhos e sanitização Windows
    ├── test_file_service.py   # Testes de gestão de ficheiros e pastas
    ├── test_database.py       # Testes de persistência SQLite
    ├── test_video_analyzer.py # Testes unitários do extrator de metadados
    └── test_download_manager.py # Testes do gestor de downloads e cancelamento
```

---

## 💻 Instalação e Execução em Ambiente de Desenvolvimento

### 1. Pré-requisitos
- **Windows 10 ou 11 (64-bit)**
- **Python 3.12+** instalado e adicionado ao `PATH`
- **FFmpeg**: Se não estiver no `PATH`, instale via winget:
  ```powershell
  winget install Gyan.FFmpeg
  ```

### 2. Configurar o Ambiente Virtual
Na pasta raiz do projeto (`c:\Gui\waveloader`), execute:
```powershell
# Criar o ambiente virtual
python -m venv .venv

# Ativar o ambiente virtual no PowerShell
.\.venv\Scripts\Activate.ps1
```

### 3. Instalar Dependências
```powershell
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 4. Executar a Aplicação
```powershell
python main.py
```

### 5. Executar os Testes Automatizados
```powershell
pytest -v tests/
```

---

## 📦 Compilação do Executável e Criador de Instalador

### 1. Gerar o Executável Windows (PyInstaller)
Para criar a distribuição independente em pasta (`onedir`) sem janela de consola de terminal:
```powershell
pyinstaller waveloader.spec --noconfirm
```
O executável compilado ficará disponível em:
`dist\waveloader\waveloader.exe`

### 2. Gerar o Instalador Windows (Inno Setup)
Tendo o compilador Inno Setup instalado, execute:
```powershell
& "C:\Users\gui\AppData\Local\Programs\Inno Setup 6\ISCC.exe" installer\waveloader_installer.iss
```
O instalador de distribuição será criado em:
`dist\installer\waveloader-setup.exe`

O instalador permite:
- Escolher o diretório de instalação do programa.
- Criar automaticamente atalhos no **Ambiente de Trabalho** (`waveloader` e alias `sttz`).
- Criar entrada no **Menu Iniciar**.
- Fornecer desinstalador nativo registado no Painel de Controlo / Aplicações do Windows.

---

## 🔒 Segurança, Direitos e Boas Práticas

- **Uso Autorizado**: O waveloader destina-se a transferir conteúdos sob permissão do utilizador, conteúdos de domínio público ou vídeos com direitos partilhados.
- **Privacidade**: Nenhum dado de navegação, palavra-passe ou histórico pessoal é transmitido para servidores de terceiros.
- **Proteção do Sistema**: Todos os nomes de ficheiros são sanitizados contra injeção de comandos ou caracteres inválidos no Windows. Ficheiros temporários parciais são removidos imediatamente em caso de cancelamento.
