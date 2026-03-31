from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

# CONFIG
NUM_QUESTOES = 20
ALTERNATIVAS = ["A", "B", "C", "D", "E"]

c = canvas.Canvas("gabarito.pdf", pagesize=A4)
width, height = A4

# -------------------------------
# FUNÇÕES
# -------------------------------
def draw_marker(x, y, size=20):
    c.rect(x, y, size, size, fill=1)

def draw_bolha(x, y, r=8):
    c.circle(x, y, r)

# -------------------------------
# MARCADORES (cantos)
# -------------------------------
margin = 40
draw_marker(margin, height - margin)
draw_marker(width - margin - 20, height - margin)
draw_marker(margin, margin)
draw_marker(width - margin - 20, margin)

# -------------------------------
# TÍTULO
# -------------------------------
c.setFont("Helvetica-Bold", 14)
c.drawString(50, height - 80, "GABARITO DE PROVA")

# -------------------------------
# IDENTIFICAÇÃO
# -------------------------------
c.setFont("Helvetica", 10)
c.drawString(50, height - 110, "Nome: ______________________________")
c.drawString(50, height - 130, "Turma: __________   Data: __________")

# -------------------------------
# QUESTÕES
# -------------------------------
start_y = height - 180
line_height = 25

for i in range(NUM_QUESTOES):
    y = start_y - i * line_height

    # número da questão
    c.drawString(50, y, f"Q{i+1}")

    # bolhas
    for j, alt in enumerate(ALTERNATIVAS):
        x = 100 + j * 40
        draw_bolha(x, y, 8)
        c.drawString(x - 3, y - 15, alt)

# salvar
c.save()

print("PDF gerado: gabarito.pdf")