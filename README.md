# 🎬 AudioToVideo Creator

Crie vídeos profissionais a partir de imagens e áudios com legenda personalizada. Interface moderna e intuitiva desenvolvida em Python.

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-2CC985?style=for-the-badge&logo=python)
![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)

## ✨ Funcionalidades

- 🖼️ **Seleção de imagem** (PNG, JPG, JPEG) como fundo do vídeo
- 🎵 **Seleção de áudio** (WAV, MP3) que define a duração do vídeo
- 📝 **Legenda personalizada** com texto que aparece no vídeo
- 🎨 **Configurações de texto**:
  - Cor do texto (seletor de cores)
  - Fonte (Arial, Verdana, Times New Roman, etc.)
  - Tamanho (12px a 72px)
  - Posição (Centro, Em cima, Embaixo)
- 📐 **Múltiplas resoluções**:
  - Full HD (1920x1080)
  - HD (1280x720)
  - SD (854x480)
  - Vertical/TikTok (1080x1920)
  - Quadrado/Instagram (1080x1080)
- 💾 **Escolha do local de salvamento**
- 📊 **Barra de progresso** inteligente com estimativa baseada na duração do áudio

## 📋 Requisitos

- Python 3.8 ou superior
- Windows (com suporte a DPI awareness)

## 🚀 Instalação

1. **Clone o repositório**

```bash
git clone https://github.com/seu-usuario/Audio-To-Video.git
cd Audio-To-Video
```

2. **Instale as dependências**

```bash
pip install customtkinter pillow
```

3. **Verifique o FFmpeg**

O projeto já inclui o FFmpeg na pasta `ffmpeg/bin/`. Não é necessário instalação adicional.

## 🎯 Como Usar

1. **Execute a aplicação**

```bash
python main.py
```

2. **Configure seu vídeo**:
   - Clique em **"Procurar"** para selecionar a imagem de fundo
   - Clique em **"Procurar"** para selecionar o áudio
   - Digite a legenda desejada (opcional)
   - Clique em **"⚙️ Configurações de Texto"** para personalizar cor, fonte, tamanho e posição
   - Escolha a resolução do vídeo
   - Selecione onde salvar o vídeo final

3. **Clique em "🎬 Criar Vídeo"** e aguarde o processamento!

## 📁 Estrutura do Projeto

```
Audio-To-Video/
├── main.py                 # Aplicação principal
├── ffmpeg/
│   └── bin/
│       ├── ffmpeg.exe      # FFmpeg para Windows
│       ├── ffplay.exe
│       └── ffprobe.exe
├── README.md               # Este arquivo
└── .gitignore              # Arquivos ignorados pelo Git
```

## 🛠️ Tecnologias

- **CustomTkinter** - Interface gráfica moderna e responsiva
- **Pillow** - Manipulação de imagens e renderização de texto
- **FFmpeg** - Codificação de vídeo profissional
- **Threading** - Processamento em background sem travar a UI

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

## 🤝 Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues e pull requests.

## 📧 Contato

Crie este projeto com ❤️ usando Python.
"# Audio-to-Video" 
