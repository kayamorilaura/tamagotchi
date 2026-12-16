# Responsável por imprimir e redimensionar e desenho das imagens.
from pathlib import Path
import cv2
import numpy as np
from PIL import Image


def load_sprite(path: Path) -> np.ndarray:
    #Abre uma imagem PNG e transforma-a
    #numa matriz NumPy com quatro canais RGBA.
    with Image.open(path) as img:
        return np.array(img.convert("RGBA"))


def resize_sprite(sprite, altura_desejada):
    """
    Redimensiona uma imagem mantendo as proporções.

    INTER_NEAREST:
    Interpolação por vizinho mais próximo.
    Preserva a aparência da pixel art.
    """

    altura, largura = sprite.shape[:2]

    # Fator de escala
    scale = altura_desejada / altura

    nova_largura = max(1, int(largura * scale))

    return cv2.resize(
        sprite,
        (nova_largura, altura_desejada),
        interpolation=cv2.INTER_NEAREST # Quadrados definidos
    )


def overlay_rgba(
    background_bgr: np.ndarray,
    sprite_rgba: np.ndarray,
    x: int,
    y: int
):
    """
    Sobrepõe um sprite à webcam.

    background_bgr: imagem da webcam
    sprite_rgba: imagem do personagem
    x: posição horizontal
    y: posição vertical
    """

    # Dimensões das duas imagens
    bg_h, bg_w = background_bgr.shape[:2]
    sp_h, sp_w = sprite_rgba.shape[:2]

    # CLIPPING:
    # Limitar o desenho à região visível da webcam

    x1 = max(x, 0)
    y1 = max(y, 0)

    x2 = min(x + sp_w, bg_w)
    y2 = min(y + sp_h, bg_h)

    # Se não existe sobreposição, não desenhar
    if x1 >= x2 or y1 >= y2:
        return background_bgr

    # Coordenadas correspondentes no sprite
    sprite_x1 = x1 - x
    sprite_y1 = y1 - y

    sprite_x2 = sprite_x1 + (x2 - x1)
    sprite_y2 = sprite_y1 + (y2 - y1)

    # Recortar a região visível do sprite
    sprite_crop = sprite_rgba[
        sprite_y1:sprite_y2,
        sprite_x1:sprite_x2
    ]

    # Separar o canal Alpha
    # Normalizar os valores de 0-255 para 0-1
    alpha = sprite_crop[:, :, 3:4] / 255.0

    # Separar os canais de cor
    sprite_rgb = sprite_crop[:, :, :3]

    # Converter RGB para BGR
    sprite_bgr = sprite_rgb[:, :, ::-1]

    # Converter para float antes dos cálculos
    bg_crop = background_bgr[
        y1:y2, x1:x2
    ].astype(np.float32)

    sp_crop = sprite_bgr.astype(np.float32)

    # ALPHA BLENDING = Resultado = alpha * sprite + (1 - alpha) * fundo
    # alpha = 0 -> completamente transparente
    # alpha = 1 -> completamente opaco


    blended = (
        alpha * sp_crop + (1 - alpha) * bg_crop
    ).astype(np.uint8)

    # Inserir o resultado na imagem da webcam
    background_bgr[y1:y2, x1:x2] = blended

    return background_bgr


def draw_label(frame, text):
    """
    Desenha uma caixa de texto informativa.
    """

    # Calcular automaticamente a largura do texto
    (width, height), baseline = cv2.getTextSize(
        text,
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        1
    )

    # Fundo da caixa
    cv2.rectangle(
        frame,
        (10, 10),
        (width + 30, height + baseline + 30),
        (30, 30, 30),
        -1
    )

    # Texto
    cv2.putText(
        frame,
        text,
        (20, height + 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        1,
        cv2.LINE_AA
    )


# ======================================
# INTERFACE RETRO - VISOR LCD
# ======================================

from config import LCD_LIGHT, LCD_DARK, LCD_STRENGTH, LCD_WAVES


def painel_transparente(frame, x1, y1, x2, y2, cor, alpha):
    # Misturar apenas a região do painel, sem copiar o frame inteiro.
    h, w = frame.shape[:2]
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(w, x2), min(h, y2)
    if x2 <= x1 or y2 <= y1:
        return frame
    roi = frame[y1:y2, x1:x2]
    fundo = np.full_like(roi, cor)
    cv2.addWeighted(fundo, alpha, roi, 1 - alpha, 0, dst=roi)
    return frame


# Guardar a textura para não recalcular as ondas em todos os frames.
_texturas_lcd = {}


def aplicar_lcd(frame):
    # A deteção usa a imagem original. O filtro serve só para apresentação.
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    t = gray.astype(np.float32)[:, :, None] / 255.0
    escuro = np.array(LCD_DARK, dtype=np.float32)
    claro = np.array(LCD_LIGHT, dtype=np.float32)
    lcd = (escuro + t * (claro - escuro)).astype(np.uint8)
    cv2.addWeighted(lcd, LCD_STRENGTH, frame, 1 - LCD_STRENGTH, 0, dst=frame)

    if LCD_WAVES:
        h, w = gray.shape
        chave = (h, w)
        if chave not in _texturas_lcd:
            y, x = np.ogrid[:h, :w]
            # Ondas suaves inspiradas no fundo do brinquedo original.
            onda = np.sin(x / 23.0 + 1.8 * np.sin(y / 54.0))
            _texturas_lcd.clear()
            _texturas_lcd[chave] = np.where(onda > 0.6, 12, 0).astype(np.uint8)
        textura = _texturas_lcd[chave]
        # Escurecer ligeiramente algumas zonas, sem esconder a pessoa.
        for canal in range(3):
            frame[:, :, canal] = cv2.subtract(frame[:, :, canal], textura)
    return frame


def draw_lcd_hud(frame, mametchi, menu):
    escuro, claro = ((20,)*3, (245,)*3) if menu.modo == "PLAY" else (LCD_DARK, LCD_LIGHT)
    h, w = frame.shape[:2]
    # Moldura fina e painel de informações do animal virtual.
    cv2.rectangle(frame, (3, 3), (w - 4, h - 4), escuro, 2)
    painel_transparente(frame, 7, 7, w - 7, 68, claro, 0.78)
    fonte = cv2.FONT_HERSHEY_SIMPLEX
    escala = min(0.65, w / 700)
    cv2.putText(frame, "TAMAGOTCHI", (14, 25), fonte, escala, escuro, 2)
    estado = f"{mametchi.estado} / {menu.modo or 'IDLE'}"

    # As barras mostram os valores reais das necessidades.
    itens = [
        ("FOOD", mametchi.saciedade),
        ("CLEAN", mametchi.higiene),
        ("FUN", mametchi.felicidade)
    ]

    largura = max(1, (w - 30) // 3)

    for i, (nome, valor) in enumerate(itens):
        x = 14 + i * largura

        # Mostrar o nome e a percentagem da necessidade.
        texto = f"{nome} {valor:.0f}%"
        cv2.putText(frame, texto, (x, 59), fonte, 0.35, escuro, 1)

        # Calcular a largura do texto para posicionar a barra.
        (largura_texto, _), _ = cv2.getTextSize(texto, fonte, 0.35, 1)

        inicio = x + largura_texto + 8
        fim = x + largura - 8

        if fim > inicio:
            cv2.rectangle(frame, (inicio, 50), (fim, 59), escuro, 1)

            cheio = int((fim - inicio - 2) * max(0, min(100, valor)) / 100)

            if cheio > 0:
                cv2.rectangle(frame, (inicio + 1, 51),
                              (inicio + cheio, 58), escuro, -1)

    return frame
