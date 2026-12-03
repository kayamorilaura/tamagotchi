
"""
MENU.PY

Responsável pela interface interativa do Tamagotchi.

Conceitos para estudar:
- Coordenadas espaciais
- Divisão de regiões da imagem
- Sobreposição de elementos gráficos
- Deteção de colisão entre ponto e retângulo
- Estados de interface
"""

import cv2
import time

from config import (
    MENU_DIR,
    MENU_HEIGHT,
    MENU_PADDING,
    MENU_ICON_SIZE,
    MENU_BACKGROUND,
    MENU_BUTTON_COLOR,
    MENU_SELECTED_COLOR,
    MENU_BORDER_COLOR,
    MENU_ICONS,
    MENU_HOLD_SECONDS,
    LCD_MENU_ALPHA,
    MENU_GRACE_SECONDS
)

from interface.renderer import load_sprite, overlay_rgba, painel_transparente


class Menu:

    def __init__(self):
        """
        Inicializa os atributos do menu.
        """

        # O menu começa fechado
        self.visivel = False

        # Lista das opções disponíveis
        self.opcoes = list(MENU_ICONS.keys())

        # Nenhuma opção selecionada inicialmente
        self.selecionado = None
        self.modo = None
        self.alvo = None
        self.inicio_selecao = None
        self.progresso = 0.0
        self.ultima_posicao_valida = None

        # Guardar as regiões dos botões
        self.botoes = {}

        # Guardar os sprites dos ícones
        self.icones = {}

        self.carregar_icones()


    # ======================================
    # CARREGAMENTO DOS ÍCONES
    # ======================================

    def carregar_icones(self):
        """
        Carrega e redimensiona as imagens
        do menu apenas uma vez.
        """

        for opcao, nome in MENU_ICONS.items():

            caminho = MENU_DIR / nome

            if not caminho.exists():

                print(f"Icone nao encontrado: {caminho}")

                continue

            sprite = load_sprite(caminho)

            altura, largura = sprite.shape[:2]

            # Ajustar o maior lado ao tamanho máximo,
            # preservando as proporções da imagem.
            escala = MENU_ICON_SIZE / max(altura, largura)

            nova_largura = max(1, round(largura * escala))
            nova_altura = max(1, round(altura * escala))

            sprite = cv2.resize(
                sprite,
                (nova_largura, nova_altura),
                interpolation=cv2.INTER_NEAREST
            )

            self.icones[opcao] = sprite


    # ======================================
    # VISIBILIDADE DO MENU
    # ======================================

    def abrir(self):
        if not self.visivel:
            self.visivel = True


    def fechar(self):

        if self.visivel:
            self.visivel = False
            self.selecionado = None
            self.botoes.clear()
            self.cancelar_selecao()

    def toggle(self):
        """
        Alterna entre aberto e fechado.
        """

        if self.visivel:
            self.fechar()
        else:
            self.abrir()


    def altura_ocupada(self):
        """
        Devolve a altura ocupada pelo menu.

        Permite ao Mametchi saber quanto espaço
        está disponível para caminhar.
        """

        if self.visivel:
            return MENU_HEIGHT

        return 0

    


    # ======================================
    # SELEÇÃO DE OPÇÕES
    # ======================================

    def selecionar(self, opcao):
        """
        Guarda a opção selecionada.
        """

        if self.visivel and opcao in self.opcoes:

            self.modo = opcao
            print(f"Opcao selecionada: {opcao}")
            self.fechar()


    def detectar_botao(self, x, y):
        """
        Verifica se um ponto (x, y) está
        dentro de algum dos botões.

        x e y são as coordenadas
        da ponta do dedo indicador.
        """

        if not self.visivel:
            return None

        for opcao, limites in self.botoes.items():

            x1, y1, x2, y2 = limites

            if x1 <= x <= x2 and y1 <= y <= y2:

                return opcao

        return None


    def cancelar_selecao(self):
        self.alvo = None
        self.inicio_selecao = None
        self.progresso = 0.0
        self.ultima_posicao_valida = None

    def calcular_botoes(self, largura, altura):
        # Cada opção ocupa um terço do visor, sem espaços mortos.
        n = len(self.opcoes)
        return {
            opcao: (i * largura // n,
                    max(0, altura - MENU_HEIGHT),
                    (i + 1) * largura // n - 1,
                    altura - 1)
            for i, opcao in enumerate(self.opcoes)
        }

    def atualizar_selecao(self, ponto, largura, altura):
        # Pequenas falhas de tracking fazem a contagem parar, não recomeçar.
        # Não confirmar uma opção enquanto o indicador estiver ausente.
        if not self.visivel:
            self.cancelar_selecao()
            return
        agora = time.monotonic()
        self.botoes = self.calcular_botoes(largura, altura)
        opcao = self.detectar_botao(*ponto) if ponto is not None else None
        if opcao is None:
            if (self.ultima_posicao_valida is not None and
                    agora - self.ultima_posicao_valida > MENU_GRACE_SECONDS):
                self.cancelar_selecao()
            return
        if opcao != self.alvo:
            self.alvo = opcao
            self.inicio_selecao = agora
            self.progresso = 0.0
        elif self.ultima_posicao_valida is not None:
            intervalo = agora - self.ultima_posicao_valida
            if intervalo > MENU_GRACE_SECONDS:
                self.inicio_selecao = agora
                self.progresso = 0.0
            else:
                # Limitar a contribuição de cada frame; evitar saltos após falhas.
                self.progresso = min(1.0, self.progresso + min(intervalo, 0.10) / MENU_HOLD_SECONDS)
        self.ultima_posicao_valida = agora
        if self.progresso >= 1.0:
            self.selecionar(opcao)


    # ======================================
    # DESENHAR O MENU
    # ======================================

    def draw(self, frame):
        """
        Desenha todos os elementos do menu
        sobre a imagem da webcam.
        """

        if not self.visivel:
            return frame

        frame_h, frame_w = frame.shape[:2]

        # Coordenada vertical onde começa o menu
        menu_y = frame_h - MENU_HEIGHT

        # Desenhar o fundo da barra inferior
        painel_transparente(frame, 0, menu_y, frame_w, frame_h,
                            MENU_BACKGROUND, LCD_MENU_ALPHA)
        cv2.line(frame, (0, menu_y), (frame_w - 1, menu_y), MENU_BORDER_COLOR, 2)

        # Dividir horizontalmente em três regiões

        self.botoes = self.calcular_botoes(frame_w, frame_h)

        for index, opcao in enumerate(self.opcoes):

            # Limites de cada botão
            x1, y1, x2, y2 = self.botoes[opcao]
            # O desenho tem margem; a zona de interação continua inteira.
            x1 += MENU_PADDING
            x2 -= MENU_PADDING
            y1 += MENU_PADDING
            y2 -= MENU_PADDING

            # Escolher a cor dependendo da seleção
            cor = (
                MENU_SELECTED_COLOR
                if self.alvo == opcao
                else MENU_BUTTON_COLOR
            )

            # Fundo do botão
            painel_transparente(frame, x1, y1, x2 + 1, y2 + 1,
                                cor, 0.65 if self.alvo == opcao else 0.18)

            # Contorno do botão
            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                MENU_BORDER_COLOR,
                2 if self.alvo == opcao else 1
            )

            # ==============================
            # DESENHAR O ÍCONE
            # ==============================

            sprite = self.icones.get(opcao)

            if sprite is not None:

                # Aumentar o ícone gradualmente durante a seleção.
                if self.alvo == opcao:
                    escala = 1.0 + 0.15 * self.progresso
                    sprite = cv2.resize(sprite, None, fx=escala, fy=escala,
                                        interpolation=cv2.INTER_NEAREST)
                icon_h, icon_w = sprite.shape[:2]

                # Centrar horizontalmente o ícone
                icon_x = (x1 + x2 - icon_w) // 2

                icon_y = y1 + max(8, (y2 - y1 - 40 - icon_h) // 2)

                frame = overlay_rgba(
                    frame,
                    sprite,
                    icon_x,
                    icon_y
                )

            if self.alvo == opcao:
                fim = x1 + int((x2 - x1) * self.progresso)
                cv2.rectangle(frame, (x1, y1), (fim, y1 + 4), MENU_BORDER_COLOR, -1)

            # ==============================
            # DESENHAR O TEXTO
            # ==============================

            fonte = cv2.FONT_HERSHEY_SIMPLEX

            (text_w, text_h), _ = cv2.getTextSize(
                opcao,
                fonte,
                0.5,
                1
            )

            # Centrar o texto no botão
            text_x = (x1 + x2 - text_w) // 2
            text_y = y2 - 28

            cv2.putText(
                frame,
                opcao,
                (text_x, text_y),
                fonte,
                0.5,
                MENU_BORDER_COLOR,
                1,
                cv2.LINE_AA
            )

            # Instrução curta e feedback visível por baixo do nome.
            dica = (f"{int(self.progresso * 100)}%" if self.alvo == opcao else "POINT 4s")
            (tw, _), _ = cv2.getTextSize(dica, fonte, 0.4, 1)
            cv2.putText(frame, dica, ((x1 + x2 - tw) // 2, y2 - 10),
                        fonte, 0.4, MENU_BORDER_COLOR, 1, cv2.LINE_AA)

        return frame
