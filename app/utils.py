
import io
import time
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
import markdown2
from bs4 import BeautifulSoup

def generate_pdf_report(sector: str, content: str) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, leftMargin=72, rightMargin=72, topMargin=72, bottomMargin=72)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='CenterTitle', parent=styles['Title'], alignment=TA_CENTER, fontSize=22, spaceAfter=18))
    styles.add(ParagraphStyle(name='Header1', parent=styles['Heading1'], fontSize=16, spaceAfter=12))
    styles.add(ParagraphStyle(name='Header2', parent=styles['Heading2'], fontSize=14, spaceAfter=10))
    styles.add(ParagraphStyle(name='NormalText', parent=styles['Normal'], fontSize=10, spaceAfter=8))

    story = []
    # Title
    story.append(Paragraph(f"{sector} Sector — Quick Report", styles['CenterTitle']))
    # Date
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    story.append(Paragraph(f"Generated: {now}", styles['NormalText']))
    story.append(Spacer(1, 12))

    # Convert markdown to HTML
    html_content = markdown2.markdown(content)
    soup = BeautifulSoup(html_content, "html.parser")

    for el in soup.children:
        if el.name == 'h1':
            story.append(Paragraph(el.text, styles['Header1']))
        elif el.name == 'h2':
            story.append(Paragraph(el.text, styles['Header2']))
        elif el.name == 'ul':
            items = [ListItem(Paragraph(li.text, styles['NormalText'])) for li in el.find_all('li')]
            story.append(ListFlowable(items, bulletType='bullet'))
        elif el.name == 'ol':
            items = [ListItem(Paragraph(li.text, styles['NormalText'])) for li in el.find_all('li')]
            story.append(ListFlowable(items, bulletType='1'))
        elif el.name == 'p':
            story.append(Paragraph(el.decode_contents(), styles['NormalText']))
        elif el.name is None and el.string:
            story.append(Paragraph(el.string, styles['NormalText']))

    doc.build(story)
    buffer.seek(0)
    return buffer