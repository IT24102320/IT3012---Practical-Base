from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

repo = Path(__file__).resolve().parent
files_to_include = [
    repo / 'agent.py',
    repo / 'visual_grid_game.py',
    repo / 'test_suite.py',
]
output_path = repo / 'Week_04_Search_Agent_Report.pdf'

c = canvas.Canvas(str(output_path), pagesize=A4)
width, height = A4
margin = 50
current_y = height - margin

c.setTitle('Week 04 Search Agent Report')
c.setFont('Helvetica-Bold', 18)
c.drawString(margin, current_y, 'Week 04 Search Agent Report')
current_y -= 28

c.setFont('Helvetica', 11)
intro = 'Implementation notes: Manhattan and Euclidean heuristic methods were added and A* planning was integrated into the SearchAgent.'
c.drawString(margin, current_y, intro)
current_y -= 24

for file_path in files_to_include:
    lines = file_path.read_text(encoding='utf-8').splitlines()
    c.setFont('Helvetica-Bold', 12)
    c.drawString(margin, current_y, str(file_path.name))
    current_y -= 18

    c.setFont('Helvetica', 8)
    for line in lines:
        if current_y < 50:
            c.showPage()
            current_y = height - margin
            c.setFont('Helvetica-Bold', 12)
            c.drawString(margin, current_y, str(file_path.name) + ' (continued)')
            current_y -= 18
            c.setFont('Helvetica', 8)

        text = line
        if len(text) > 100:
            chunks = [text[i:i+100] for i in range(0, len(text), 100)]
            for chunk in chunks:
                c.drawString(margin, current_y, chunk)
                current_y -= 10
                if current_y < 50:
                    c.showPage()
                    current_y = height - margin
                    c.setFont('Helvetica', 8)
        else:
            c.drawString(margin, current_y, text)
            current_y -= 10

    current_y -= 8

c.save()
print(f'PDF_CREATED::{output_path.resolve()}')
