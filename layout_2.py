from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm

# -------------------------------
# CONFIGURAÇÕES
# -------------------------------
NUM_QUESTOES = 20
ALTERNATIVAS = 5
MARGEM = 20 * mm
ESPACO_Y = 25 * mm  # espaço entre linhas de questões
ESPACO_X = 30 * mm  # espaço entre alternativas
BOLHA_RAIO = 5 * mm

# Arquivo de saída
ARQUIVO_PDF = "prova.pdf"

# -------------------------------
# CRIAR PDF
# -------------------------------
c = canvas.Canvas(ARQUIVO_PDF, pagesize=A4)
largura, altura = A4

# -------------------------------
# DESENHAR MARCADORES (cantos)
# -------------------------------
TAM_MARKER = 10 * mm
# topo-esquerdo
c.rect(MARGEM - TAM_MARKER/2, altura - MARGEM - TAM_MARKER/2, TAM_MARKER, TAM_MARKER, fill=1)
# topo-direito
c.rect(largura - MARGEM - TAM_MARKER/2, altura - MARGEM - TAM_MARKER/2, TAM_MARKER, TAM_MARKER, fill=1)
# baixo-esquerdo
c.rect(MARGEM - TAM_MARKER/2, MARGEM - TAM_MARKER/2, TAM_MARKER, TAM_MARKER, fill=1)
# baixo-direito
c.rect(largura - MARGEM - TAM_MARKER/2, MARGEM - TAM_MARKER/2, TAM_MARKER, TAM_MARKER, fill=1)

# -------------------------------
# DESENHAR QUESTÕES E BOLHAS
# -------------------------------
y_inicio = altura - MARGEM - 30  # começar abaixo do marcador
for i in range(NUM_QUESTOES):
    y = y_inicio - i * ESPACO_Y
    # número da questão
    c.drawString(MARGEM, y, f"{i+1}.")
    # alternativas
    for j in range(ALTERNATIVAS):
        x = MARGEM + 20 + j * ESPACO_X
        c.circle(x, y, BOLHA_RAIO, fill=0)

# -------------------------------
# SALVAR PDF
# -------------------------------
c.save()
print(f"PDF gerado: {ARQUIVO_PDF}")