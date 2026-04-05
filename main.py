import customtkinter as ctk
from tkinter import filedialog, messagebox, colorchooser
import subprocess
import os
import tempfile
from PIL import Image, ImageDraw, ImageFont
import threading
import ctypes

# Configuração de DPI awareness para Windows
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except:
    pass

# Configuração inicial do CustomTkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class SettingsWindow(ctk.CTkToplevel):
    """Janela de configurações de texto"""

    def __init__(self, parent, callback):
        super().__init__(parent)
        self.callback = callback
        self.title("Configurações do Texto")
        self.geometry("420x520")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        # Configurações iniciais
        self.text_color = "#FFFFFF"
        self.font_family = "Arial"
        self.font_size = 24
        self.text_position = "center"

        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Frame superior
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 10), sticky="ew")
        ctk.CTkLabel(header, text="Personalização do Texto",
                     font=ctk.CTkFont(size=20, weight="bold")).pack(anchor="w")

        # Cor do texto
        ctk.CTkLabel(self, text="Cor do Texto:", font=ctk.CTkFont(size=14)).grid(
            row=1, column=0, padx=20, pady=10, sticky="w")
        self.color_btn = ctk.CTkButton(self, text="Escolher Cor", command=self._choose_color,
                                       fg_color=self.text_color, text_color="#000000",
                                       hover_color=self._darken_color(self.text_color),
                                       height=35, font=ctk.CTkFont(size=13))
        self.color_btn.grid(row=1, column=1, padx=20, pady=10, sticky="w")

        # Fonte
        ctk.CTkLabel(self, text="Fonte:", font=ctk.CTkFont(size=14)).grid(
            row=2, column=0, padx=20, pady=10, sticky="w")
        self.font_var = ctk.StringVar(value=self.font_family)
        fonts = ["Arial", "Verdana", "Times New Roman", "Courier New", "Georgia", "Impact", "Comic Sans MS"]
        self.font_combo = ctk.CTkComboBox(self, values=fonts, variable=self.font_var,
                                          height=35, font=ctk.CTkFont(size=13), width=180)
        self.font_combo.grid(row=2, column=1, padx=20, pady=10, sticky="w")

        # Tamanho
        ctk.CTkLabel(self, text="Tamanho:", font=ctk.CTkFont(size=14)).grid(
            row=3, column=0, padx=20, pady=10, sticky="w")
        self.size_var = ctk.StringVar(value=str(self.font_size))
        sizes = [str(s) for s in range(12, 73, 2)]
        self.size_combo = ctk.CTkComboBox(self, values=sizes, variable=self.size_var,
                                          height=35, font=ctk.CTkFont(size=13), width=100)
        self.size_combo.grid(row=3, column=1, padx=20, pady=10, sticky="w")

        # Posição
        ctk.CTkLabel(self, text="Posição:", font=ctk.CTkFont(size=14)).grid(
            row=4, column=0, padx=20, pady=10, sticky="w")
        self.pos_var = ctk.StringVar(value="center")

        pos_frame = ctk.CTkFrame(self, fg_color="transparent")
        pos_frame.grid(row=4, column=1, padx=20, pady=10, sticky="w")

        positions = [("Centro", "center"), ("Em cima", "top"), ("Embaixo", "bottom")]
        for i, (text, val) in enumerate(positions):
            rb = ctk.CTkRadioButton(pos_frame, text=text, variable=self.pos_var, value=val,
                                    font=ctk.CTkFont(size=13))
            rb.pack(anchor="w", pady=2)

        # Frame inferior com botão salvar
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=5, column=0, columnspan=2, padx=20, pady=30, sticky="ew")

        save_btn = ctk.CTkButton(btn_frame, text="Salvar Configurações", command=self._save,
                                 fg_color="#2CC985", hover_color="#25A56D",
                                 height=45, font=ctk.CTkFont(size=15, weight="bold"),
                                 corner_radius=12)
        save_btn.pack(fill="x")

    def _choose_color(self):
        color = colorchooser.askcolor(color=self.text_color)[1]
        if color:
            self.text_color = color
            self.color_btn.configure(fg_color=color, text_color=self._get_contrast_color(color))

    def _get_contrast_color(self, hex_color):
        """Retorna cor de contraste (preto ou branco)"""
        r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
        luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
        return "#000000" if luminance > 0.5 else "#FFFFFF"

    def _darken_color(self, hex_color):
        """Escurece ligeiramente a cor para hover"""
        r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
        factor = 0.85
        r, g, b = int(r * factor), int(g * factor), int(b * factor)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _save(self):
        self.font_family = self.font_var.get()
        self.font_size = int(self.size_var.get())
        self.text_position = self.pos_var.get()
        if self.callback:
            self.callback({
                "text_color": self.text_color,
                "font_family": self.font_family,
                "font_size": self.font_size,
                "text_position": self.text_position
            })
        self.destroy()


class VideoCreatorApp(ctk.CTk):
    """Aplicação principal de criação de vídeo"""

    FFMPEG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ffmpeg", "bin", "ffmpeg.exe")

    def __init__(self):
        super().__init__()
        self.title("AudioToVideo Creator")
        self.geometry("750x720")
        self.resizable(False, False)

        # Variáveis de estado
        self.image_path = ""
        self.audio_path = ""
        self.save_path = ""
        self.text_settings = {
            "text_color": "#FFFFFF",
            "font_family": "Arial",
            "font_size": 24,
            "text_position": "center"
        }

        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Frame principal com scroll
        self.main_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.main_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)

        # ===== Cabeçalho =====
        header_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=10, pady=(10, 15), sticky="ew")

        icon_label = ctk.CTkLabel(header_frame, text="🎬", font=ctk.CTkFont(size=36))
        icon_label.grid(row=0, column=0, sticky="w", padx=(0, 12))

        title_label = ctk.CTkLabel(header_frame, text="AudioToVideo Creator",
                                   font=ctk.CTkFont(size=24, weight="bold"))
        title_label.grid(row=0, column=1, sticky="w")

        subtitle_label = ctk.CTkLabel(header_frame, text="Transforme imagens e áudios em vídeos profissionais",
                                      font=ctk.CTkFont(size=12), text_color="gray")
        subtitle_label.grid(row=1, column=0, columnspan=2, sticky="w", pady=(2, 0))

        # Separador
        sep1 = ctk.CTkFrame(self.main_frame, height=2, fg_color="#3B3B3B")
        sep1.grid(row=1, column=0, padx=10, pady=10, sticky="ew")

        # ===== Seção: Imagem =====
        img_section = self._create_section(self.main_frame, "Imagem de Fundo", "Escolha a imagem que será usada no vídeo", row=2)
        self.img_label = ctk.CTkLabel(img_section, text="📷  Nenhuma imagem selecionada",
                                      font=ctk.CTkFont(size=13), text_color="gray",
                                      anchor="w", height=38, corner_radius=8)
        self.img_label.grid(row=1, column=0, padx=10, pady=(5, 8), sticky="ew")

        browse_img_btn = ctk.CTkButton(img_section, text="Procurar", command=self._select_image,
                                       width=90, height=34, corner_radius=8,
                                       font=ctk.CTkFont(size=12))
        browse_img_btn.grid(row=1, column=1, padx=10, pady=(5, 8))

        # ===== Seção: Áudio =====
        audio_section = self._create_section(self.main_frame, "Áudio", "Selecione o arquivo de áudio", row=3)
        self.audio_label = ctk.CTkLabel(audio_section, text="🎵  Nenhum áudio selecionado",
                                        font=ctk.CTkFont(size=13), text_color="gray",
                                        anchor="w", height=38, corner_radius=8)
        self.audio_label.grid(row=1, column=0, padx=10, pady=(5, 8), sticky="ew")

        browse_audio_btn = ctk.CTkButton(audio_section, text="Procurar", command=self._select_audio,
                                         width=90, height=34, corner_radius=8,
                                         font=ctk.CTkFont(size=12))
        browse_audio_btn.grid(row=1, column=1, padx=10, pady=(5, 8))

        # ===== Seção: Legenda =====
        caption_section = self._create_section(self.main_frame, "Legenda / Texto", "Texto que aparecerá no vídeo", row=4)
        self.caption_entry = ctk.CTkEntry(caption_section, placeholder_text="Digite sua legenda aqui...",
                                          height=40, font=ctk.CTkFont(size=13), corner_radius=8)
        self.caption_entry.grid(row=1, column=0, columnspan=2, padx=10, pady=(5, 8), sticky="ew")

        # ===== Seção: Configurações do Texto =====
        text_section = self._create_section(self.main_frame, "Personalização", "Configure aparência e posição do texto", row=5)
        settings_btn = ctk.CTkButton(text_section, text="⚙️  Configurações de Texto",
                                     command=self._open_settings, height=40, corner_radius=8,
                                     fg_color="#3B3B3B", hover_color="#505050",
                                     font=ctk.CTkFont(size=13))
        settings_btn.grid(row=1, column=0, columnspan=2, padx=10, pady=(5, 8), sticky="ew")

        # Preview das configurações atuais
        self.settings_preview = ctk.CTkLabel(text_section, text="Branco | Arial | 24px | Centro",
                                             font=ctk.CTkFont(size=11), text_color="gray")
        self.settings_preview.grid(row=2, column=0, columnspan=2, padx=10, pady=(0, 8))

        # ===== Seção: Resolução =====
        res_section = self._create_section(self.main_frame, "Resolução do Vídeo", "Escolha a qualidade do vídeo", row=6)
        self.res_var = ctk.StringVar(value="1920x1080 (Full HD)")
        resolutions = [
            "1920x1080 (Full HD)",
            "1280x720 (HD)",
            "854x480 (SD)",
            "640x360",
            "1080x1920 (Vertical/TikTok)",
            "1080x1080 (Quadrado/Instagram)"
        ]
        self.res_combo = ctk.CTkComboBox(res_section, values=resolutions, variable=self.res_var,
                                         height=40, font=ctk.CTkFont(size=12), corner_radius=8)
        self.res_combo.grid(row=1, column=0, columnspan=2, padx=10, pady=(5, 8), sticky="ew")

        # ===== Seção: Salvamento =====
        save_section = self._create_section(self.main_frame, "Local de Salvamento", "Onde salvar o vídeo final", row=7)
        self.save_label = ctk.CTkLabel(save_section, text="📁  Nenhum local selecionado",
                                       font=ctk.CTkFont(size=13), text_color="gray",
                                       anchor="w", height=38, corner_radius=8)
        self.save_label.grid(row=1, column=0, padx=10, pady=(5, 5), sticky="ew")

        browse_save_btn = ctk.CTkButton(save_section, text="Procurar", command=self._select_save_path,
                                        width=90, height=34, corner_radius=8,
                                        font=ctk.CTkFont(size=12))
        browse_save_btn.grid(row=1, column=1, padx=10, pady=(5, 5))

        # Separador final
        sep2 = ctk.CTkFrame(self.main_frame, height=2, fg_color="#3B3B3B")
        sep2.grid(row=8, column=0, padx=10, pady=12, sticky="ew")

        # ===== Botão Criar Vídeo =====
        create_btn = ctk.CTkButton(self.main_frame, text="🎬  Criar Vídeo", command=self._create_video,
                                   height=52, font=ctk.CTkFont(size=16, weight="bold"),
                                   fg_color="#2CC985", hover_color="#25A56D",
                                   corner_radius=12)
        create_btn.grid(row=9, column=0, padx=10, pady=(12, 8), sticky="ew")

        # Barra de progresso
        self.progress = ctk.CTkProgressBar(self.main_frame, height=8, corner_radius=10,
                                           progress_color="#2CC985")
        self.progress.grid(row=10, column=0, padx=10, pady=(0, 6), sticky="ew")
        self.progress.set(0)

        # Status label
        self.status_label = ctk.CTkLabel(self.main_frame, text="", font=ctk.CTkFont(size=13),
                                         text_color="#2CC985")
        self.status_label.grid(row=11, column=0, padx=10, pady=4)

    def _create_section(self, parent, title, description, row):
        """Cria um frame de seção com título e descrição"""
        frame = ctk.CTkFrame(parent, fg_color="#2B2B2B", corner_radius=15)
        frame.grid(row=row, column=0, columnspan=2, padx=10, pady=8, sticky="ew")
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=0)

        title_lbl = ctk.CTkLabel(frame, text=title, font=ctk.CTkFont(size=14, weight="bold"))
        title_lbl.grid(row=0, column=0, padx=15, pady=(10, 2), sticky="w")

        desc_lbl = ctk.CTkLabel(frame, text=description, font=ctk.CTkFont(size=11), text_color="gray")
        desc_lbl.grid(row=0, column=1, padx=15, pady=(10, 2), sticky="e")

        return frame

    def _open_settings(self):
        """Abre janela de configurações de texto"""
        def on_save(settings):
            self.text_settings = settings
            self.settings_preview.configure(
                text=f"{settings['text_color']} | {settings['font_family']} | {settings['font_size']}px | {settings['text_position']}"
            )
            self.status_label.configure(text="✓ Configurações salvas!")
            self.after(2000, lambda: self.status_label.configure(text=""))

        SettingsWindow(self, on_save)

    def _select_image(self):
        """Seleciona imagem PNG ou JPG"""
        path = filedialog.askopenfilename(
            title="Selecionar Imagem",
            filetypes=[("Imagens", "*.png *.jpg *.jpeg"), ("Todos os arquivos", "*.*")]
        )
        if path:
            self.image_path = path
            self.img_label.configure(text=f"📷  {os.path.basename(path)}", text_color="white")

    def _select_audio(self):
        """Seleciona áudio WAV ou MP3"""
        path = filedialog.askopenfilename(
            title="Selecionar Áudio",
            filetypes=[("Áudio", "*.wav *.mp3"), ("Todos os arquivos", "*.*")]
        )
        if path:
            self.audio_path = path
            self.audio_label.configure(text=f"🎵  {os.path.basename(path)}", text_color="white")

    def _select_save_path(self):
        """Seleciona onde salvar o vídeo"""
        path = filedialog.asksaveasfilename(
            title="Salvar Vídeo Como",
            defaultextension=".mp4",
            filetypes=[("Vídeo MP4", "*.mp4"), ("Todos os arquivos", "*.*")]
        )
        if path:
            self.save_path = path
            display_path = path if len(path) < 50 else "..." + path[-47:]
            self.save_label.configure(text=f"📁  {display_path}", text_color="white")

    def _get_resolution(self):
        """Extrai resolução da seleção"""
        res_str = self.res_var.get()
        res_part = res_str.split(" ")[0]
        if "x" in res_part:
            w, h = res_part.split("x")
            return int(w), int(h)
        return 1920, 1080

    def _create_temp_image_with_text(self, width, height):
        """Cria imagem temporária com texto/legenda usando Pillow"""
        # Carrega imagem base
        base_img = Image.open(self.image_path).convert("RGBA")
        base_img = base_img.resize((width, height), Image.LANCZOS)

        # Adiciona texto se houver legenda
        caption = self.caption_entry.get().strip()
        if caption:
            draw = ImageDraw.Draw(base_img)
            font_size = self.text_settings["font_size"]
            font_family = self.text_settings["font_family"]

            # Tenta carregar fonte TrueType
            font = self._load_font(font_family, font_size)

            # Cor do texto
            text_color = self.text_settings["text_color"]
            r, g, b = int(text_color[1:3], 16), int(text_color[3:5], 16), int(text_color[5:7], 16)

            # Posição do texto
            position = self.text_settings["text_position"]
            bbox = draw.textbbox((0, 0), caption, font=font)
            text_w = bbox[2] - bbox[0]
            text_h = bbox[3] - bbox[1]

            x = (width - text_w) // 2

            if position == "top":
                y = int(height * 0.1)
            elif position == "bottom":
                y = int(height * 0.85)
            else:  # center
                y = (height - text_h) // 2

            # Sombra para melhor legibilidade
            shadow_offset = 2
            draw.text((x + shadow_offset, y + shadow_offset), caption, fill=(0, 0, 0, 180), font=font)
            draw.text((x, y), caption, fill=(r, g, b, 255), font=font)

        # Salva em arquivo temporário
        temp_path = os.path.join(tempfile.gettempdir(), "videocreator_input.png")
        base_img.convert("RGB").save(temp_path)
        return temp_path

    def _load_font(self, font_family, font_size):
        """Carrega fonte TrueType"""
        font_map = {
            "Arial": "arial.ttf",
            "Verdana": "verdana.ttf",
            "Times New Roman": "times.ttf",
            "Courier New": "cour.ttf",
            "Georgia": "georgia.ttf",
            "Impact": "impact.ttf",
            "Comic Sans MS": "comic.ttf"
        }
        font_file = font_map.get(font_family, "arial.ttf")
        try:
            return ImageFont.truetype(font_file, font_size)
        except (IOError, OSError):
            try:
                return ImageFont.truetype(f"C:/Windows/Fonts/{font_file}", font_size)
            except (IOError, OSError):
                return ImageFont.load_default()

    def _create_video(self):
        """Gera o vídeo usando ffmpeg em thread separada"""
        # Validações
        if not self.image_path:
            messagebox.showerror("Erro", "Selecione uma imagem!")
            return
        if not self.audio_path:
            messagebox.showerror("Erro", "Selecione um áudio!")
            return
        if not self.save_path:
            messagebox.showerror("Erro", "Selecione onde salvar o vídeo!")
            return

        # Verifica ffmpeg
        if not os.path.exists(self.FFMPEG_PATH):
            messagebox.showerror("Erro", f"FFmpeg não encontrado em:\n{self.FFMPEG_PATH}")
            return

        # Tenta obter duração do áudio para progresso realista
        duration_secs = 0
        try:
            probe_cmd = [
                self.FFMPEG_PATH, "-i", self.audio_path,
                "-f", "null", "-"
            ]
            probe_result = subprocess.run(
                probe_cmd, capture_output=True, text=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            for line in probe_result.stderr.split("\n"):
                if "Duration:" in line:
                    dur_str = line.split("Duration:")[1].split(",")[0].strip()
                    parts = dur_str.split(":")
                    duration_secs = float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
                    break
        except:
            pass

        # Atualiza UI
        self.status_label.configure(text="⏳ Processando... Aguarde")
        self.progress.set(0)

        # Thread de encoding
        result = {"success": False, "error": None}

        def encode_worker():
            temp_img = None
            try:
                width, height = self._get_resolution()
                temp_img = self._create_temp_image_with_text(width, height)

                cmd = [
                    self.FFMPEG_PATH,
                    "-r", "1",
                    "-loop", "1",
                    "-i", temp_img,
                    "-i", self.audio_path,
                    "-c:a", "copy",
                    "-c:v", "libx264",
                    "-preset", "ultrafast",
                    "-tune", "stillimage",
                    "-pix_fmt", "yuv420p",
                    "-vsync", "cfr",
                    "-shortest",
                    "-y",
                    self.save_path
                ]

                process = subprocess.run(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                result["success"] = (process.returncode == 0)
            except Exception as e:
                result["error"] = str(e)
            finally:
                if temp_img and os.path.exists(temp_img):
                    try:
                        os.remove(temp_img)
                    except:
                        pass

        # Inicia encoding em background
        thread = threading.Thread(target=encode_worker, daemon=True)
        thread.start()

        # Loop de progresso no main thread
        def check_progress():
            if thread.is_alive():
                current = self.progress.get()
                # Calcula incremento baseado na duração
                if duration_secs > 0:
                    # 80% do progresso durante encoding, distribuído pela duração
                    increment = 0.8 / (duration_secs * 8)  # atualiza a cada 125ms
                else:
                    increment = 0.006
                self.progress.set(min(current + increment, 0.85))
                self.after(125, check_progress)
            else:
                # Encoding terminou
                if result["success"]:
                    self.progress.set(1)
                    self.status_label.configure(text="✓ Vídeo criado com sucesso!")
                    messagebox.showinfo(
                        "Sucesso", f"Vídeo criado com sucesso!\n\n{self.save_path}"
                    )
                else:
                    self.status_label.configure(text="✗ Erro ao criar vídeo!", text_color="#FF4444")
                    err_msg = result.get("error", "Erro desconhecido")
                    messagebox.showerror("Erro", f"Ocorreu um erro:\n{err_msg}")

        # Inicia verificação após 300ms
        self.after(300, check_progress)


if __name__ == "__main__":
    app = VideoCreatorApp()
    app.mainloop()
