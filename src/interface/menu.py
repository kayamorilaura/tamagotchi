#Menu gestual: zonas de seleção, temporizador e desenho LCD do menu
import time
import cv2
from config import (
    MENU_DIR, MENU_HEIGHT, MENU_PADDING, MENU_ICON_SIZE,
    MENU_BACKGROUND, MENU_BUTTON_COLOR, MENU_SELECTED_COLOR,
    MENU_BORDER_COLOR, MENU_ICONS, MENU_HOLD_SECONDS,
    LCD_MENU_ALPHA, MENU_GRACE_SECONDS,
)
from interface.renderer import load_sprite, overlay_rgba, painel_transparente


class Menu:
    def __init__(self):
        self.visivel = False
        self.modo = None
        self.opcoes = list(MENU_ICONS)
        self.botoes = {}
        self.icones = self.carregar_icones()
        self.cancelar_selecao()

    def carregar_icones(self):
        icones = {}
        for opcao, nome in MENU_ICONS.items():
            caminho = MENU_DIR / nome
            if caminho.exists():
                sprite = load_sprite(caminho)
                escala = MENU_ICON_SIZE / max(sprite.shape[:2])
                tamanho = (max(1, round(sprite.shape[1] * escala)),
                           max(1, round(sprite.shape[0] * escala)))
                icones[opcao] = cv2.resize(sprite, tamanho, interpolation=cv2.INTER_NEAREST)
        return icones

    def abrir(self):
        self.visivel = True

    def fechar(self):
        self.visivel = False
        self.botoes.clear()
        self.cancelar_selecao()

    def toggle(self):
        self.fechar() if self.visivel else self.abrir()

    def altura_ocupada(self):
        return MENU_HEIGHT if self.visivel else 0

    def selecionar(self, opcao):
        if self.visivel and opcao in self.opcoes:
            self.modo = opcao
            print(f"Opcao selecionada: {opcao}")
            self.fechar()

    def calcular_botoes(self, largura, altura):
        # Cada botão ocupa um terço da largura, sem espaços mortos.
        n = len(self.opcoes)
        return {opcao: (i * largura // n, max(0, altura - MENU_HEIGHT),
                        (i + 1) * largura // n - 1, altura - 1)
                for i, opcao in enumerate(self.opcoes)}

    def detectar_botao(self, x, y):
        if not self.visivel:
            return None
        return next((opcao for opcao, (x1, y1, x2, y2) in self.botoes.items()
                     if x1 <= x <= x2 and y1 <= y <= y2), None)

    def cancelar_selecao(self):
        self.alvo = None
        self.progresso = 0.0
        self.ultimo_valido = None
        self.pausado = False

    def atualizar_selecao(self, ponto, largura, altura):
        if not self.visivel:
            self.cancelar_selecao()
            return
        agora = time.monotonic()
        self.botoes = self.calcular_botoes(largura, altura)
        opcao = self.detectar_botao(*ponto) if ponto is not None else None
        # Uma falha breve de tracking pausa a contagem; uma longa cancela.
        if opcao is None:
            if self.ultimo_valido is not None and agora - self.ultimo_valido > MENU_GRACE_SECONDS:
                self.cancelar_selecao()
            else:
                self.pausado = True
            return
        if opcao != self.alvo or self.ultimo_valido is None or agora - self.ultimo_valido > MENU_GRACE_SECONDS:
            self.alvo, self.progresso = opcao, 0.0
        elif not self.pausado:
            self.progresso = min(1.0, self.progresso + (agora - self.ultimo_valido) / MENU_HOLD_SECONDS)
        self.ultimo_valido, self.pausado = agora, False
        if self.progresso >= 1.0:
            self.selecionar(opcao)

    def update(self, evento, ponto, largura, altura):
        # Ações discretas: só reagem a um gesto confirmado e novo.
        if evento == "FIST":
            self.abrir()
        elif evento == "OPEN_HAND":
            self.fechar()
        self.atualizar_selecao(ponto, largura, altura)

    def draw(self, frame):
        if not self.visivel:
            return frame
        h, w = frame.shape[:2]
        topo = max(0, h - MENU_HEIGHT)
        painel_transparente(frame, 0, topo, w, h, MENU_BACKGROUND, LCD_MENU_ALPHA)
        cv2.line(frame, (0, topo), (w - 1, topo), MENU_BORDER_COLOR, 2)
        self.botoes = self.calcular_botoes(w, h)
        for opcao, limites in self.botoes.items():
            self.desenhar_botao(frame, opcao, limites)
        return frame

    def desenhar_botao(self, frame, opcao, limites):
        x1, y1, x2, y2 = limites
        x1, y1 = x1 + MENU_PADDING, y1 + MENU_PADDING
        x2, y2 = x2 - MENU_PADDING, y2 - MENU_PADDING
        ativo = self.alvo == opcao
        cor = MENU_SELECTED_COLOR if ativo else MENU_BUTTON_COLOR
        painel_transparente(frame, x1, y1, x2 + 1, y2 + 1, cor, 0.65 if ativo else 0.18)
        cv2.rectangle(frame, (x1, y1), (x2, y2), MENU_BORDER_COLOR, 2 if ativo else 1)
        sprite = self.icones.get(opcao)
        if sprite is not None:
            escala = 1 + 0.15 * self.progresso if ativo else 1
            sprite = cv2.resize(sprite, None, fx=escala, fy=escala, interpolation=cv2.INTER_NEAREST)
            ih, iw = sprite.shape[:2]
            overlay_rgba(frame, sprite, (x1 + x2 - iw) // 2, y1 + max(8, (y2 - y1 - 40 - ih) // 2))
        if ativo:
            fim = x1 + int((x2 - x1) * self.progresso)
            cv2.rectangle(frame, (x1, y1), (fim, y1 + 4), MENU_BORDER_COLOR, -1)
        self.texto_centrado(frame, opcao, x1, x2, y2 - 28, 0.5)
        dica = f"{int(self.progresso * 100)}%" if ativo else f"POINT {MENU_HOLD_SECONDS:g}s"
        self.texto_centrado(frame, dica, x1, x2, y2 - 10, 0.4)

    @staticmethod
    def texto_centrado(frame, texto, x1, x2, y, escala):
        fonte = cv2.FONT_HERSHEY_SIMPLEX
        (w, _), _ = cv2.getTextSize(texto, fonte, escala, 1)
        cv2.putText(frame, texto, ((x1 + x2 - w) // 2, y), fonte,
                    escala, MENU_BORDER_COLOR, 1, cv2.LINE_AA)
