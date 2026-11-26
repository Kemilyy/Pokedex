from copy import deepcopy
from pathlib import Path
import shutil
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

src = Path(r'C:\Users\kemil\Downloads\Template relatório final AH  (3).docx')
out = Path(r'C:\Users\kemil\Projects\Pokedex\Relatorio_Avaliacao_Heuristica_Wisp.docx')
shutil.copy2(src, out)
doc = Document(out)
body = doc._element.body
for child in list(body):
    if child.tag != qn('w:sectPr'):
        body.remove(child)

PURPLE = '493078'
LAVENDER = 'EEE8F6'
GRAY = 'F5F3F7'
DARK = '25212C'
WHITE = 'FFFFFF'

def set_run(run, size=11, bold=False, color=DARK, italic=False):
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)

def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        tcPr.append(shd)
    shd.set(qn('w:fill'), fill)

def cell_margins(cell, top=85, start=120, bottom=85, end=120):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in('w:tcMar')
    if tcMar is None:
        tcMar = OxmlElement('w:tcMar'); tcPr.append(tcMar)
    for m, v in [('top', top), ('start', start), ('bottom', bottom), ('end', end)]:
        node = tcMar.find(qn(f'w:{m}'))
        if node is None: node = OxmlElement(f'w:{m}'); tcMar.append(node)
        node.set(qn('w:w'), str(v)); node.set(qn('w:type'), 'dxa')

def set_cell_text(cell, text, bold=False, color=DARK, size=10.5):
    cell.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(text); set_run(r, size, bold, color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    cell_margins(cell)

def add_para(text='', size=11, bold=False, color=DARK, before=0, after=5, align=None, italic=False, keep=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.08
    if align is not None: p.alignment = align
    if keep: p.paragraph_format.keep_with_next = True
    if text:
        r=p.add_run(text); set_run(r,size,bold,color,italic)
    return p

def add_heading(text, level=1):
    sizes = {1: 15, 2: 12.5, 3: 11.5}
    return add_para(text, size=sizes[level], bold=True, color=PURPLE, before=9 if level==1 else 5, after=4, keep=True)

def add_visual_evidence(caption, image_path, width=5.7):
    p=doc.add_paragraph()
    p.paragraph_format.page_break_before=True
    p.paragraph_format.space_after=Pt(7)
    p.paragraph_format.keep_with_next=True
    p.alignment=WD_ALIGN_PARAGRAPH.LEFT
    r=p.add_run(caption); set_run(r,10.5,True,PURPLE)
    img=doc.add_paragraph()
    img.alignment=WD_ALIGN_PARAGRAPH.CENTER
    img.paragraph_format.space_after=Pt(0)
    img.add_run().add_picture(str(image_path),width=Inches(width))

def add_bullet(text):
    p = doc.add_paragraph(style='List Paragraph' if 'List Paragraph' in [s.name for s in doc.styles] else 'Normal')
    p.paragraph_format.left_indent = Inches(.25)
    p.paragraph_format.first_line_indent = Inches(-.15)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.05
    r=p.add_run('• ' + text); set_run(r,10.5)
    return p

def add_table(headers, rows, widths, header=True):
    t=doc.add_table(rows=0, cols=len(headers))
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.autofit=False
    for i,w in enumerate(widths): t.columns[i].width=Inches(w)
    if header:
        cells=t.add_row().cells
        for i,h in enumerate(headers):
            set_cell_text(cells[i],h,True,WHITE,10)
            shade(cells[i],PURPLE)
            cells[i].width=Inches(widths[i])
    for row in rows:
        cells=t.add_row().cells
        for i,val in enumerate(row):
            cells[i].width=Inches(widths[i])
            set_cell_text(cells[i],str(val),False,DARK,10)
            if i==0 and len(headers)==2:
                shade(cells[i],LAVENDER)
                for r in cells[i].paragraphs[0].runs: r.font.bold=True
            elif len(rows)%2==0 and len(rows)%2:
                shade(cells[i],GRAY)
    for row in t.rows:
        trPr=row._tr.get_or_add_trPr(); trPr.append(OxmlElement('w:cantSplit'))
    spacer=doc.add_paragraph(); spacer.paragraph_format.space_after=Pt(2); spacer.paragraph_format.space_before=Pt(0)
    return t

# Page setup follows the A4 reference.
for sec in doc.sections:
    sec.page_width=Inches(8.27); sec.page_height=Inches(11.69)
    sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
    sec.header_distance=sec.footer_distance=Inches(.5)

p=add_para('Relatório individual de avaliação heurística',20,True,PURPLE,after=2,align=WD_ALIGN_PARAGRAPH.CENTER,keep=True)
add_para('Wisp · comunidade literária',13,True,DARK,after=9,align=WD_ALIGN_PARAGRAPH.CENTER)
add_para('Sistema avaliado: https://wisp-comunidade-literaria.builtox17.chatgpt.site/',9.5,False,PURPLE,after=8,align=WD_ALIGN_PARAGRAPH.CENTER)
add_heading('Introdução',1)
add_para('Este relatório registra uma avaliação heurística individual do protótipo Wisp, uma comunidade literária para encontrar leitores, participar de clubes, conversar sobre livros e organizar encontros. A análise percorreu as seis tarefas do roteiro e aplicou as dez heurísticas de Nielsen. Foram encontrados dois problemas com evidência reproduzível; os principais fluxos de tarefa foram concluídos.',11)
add_heading('Objetivo da avaliação',2)
add_para('Verificar se uma pessoa consegue personalizar o perfil, encontrar leitores com interesses comuns, escolher um clube, participar de discussões, salvar e recomendar livros e gerenciar encontros com autonomia e retorno claro da interface.',11)
add_heading('Cenário e método',2)
add_para('A avaliação começou pelo perfil fictício existente de Marina Costa, conforme o roteiro, sem usar o cadastro indisponível. As tarefas foram executadas individualmente no protótipo em 26 de novembro de 2026. Usei dados de teste para mensagem, comentário e publicação; a presença do encontro foi confirmada e depois cancelada, e a tentativa de sair do clube foi cancelada na confirmação. Também experimentei uma busca sem resultados e observei um fluxo em janela estreita (aproximadamente 534 px de largura).',11)
add_para('A gravidade segue a escala do roteiro: 0 = sem problema; 1 = cosmético; 2 = pequeno; 3 = grave; 4 = crítico. As evidências combinam registros textuais dos estados apresentados e capturas visuais das telas observadas.',10.5,italic=True)
add_heading('Heurísticas consideradas',2)
for h in [
'1. Visibilidade do estado do sistema',
'2. Correspondência entre o sistema e o mundo real',
'3. Controle e liberdade do usuário',
'4. Consistência e padrões',
'5. Prevenção de erros',
'6. Reconhecimento em vez de memorização',
'7. Flexibilidade e eficiência de uso',
'8. Estética e design minimalista',
'9. Reconhecimento, diagnóstico e recuperação de erros',
'10. Ajuda e documentação']:
    add_bullet(h)
add_para('Avaliador(a): ______________________________________________',10.5,before=4,after=3)
add_heading('Principais problemas',1)

findings=[
('Problema 1 · Filtros de leitores não cobrem os gêneros exibidos',[
('Atividade','T2 · Encontrar um leitor'),
('Descrição do problema','Na tela Descobrir leitores, os filtros por gênero oferecem apenas Ficção brasileira, Realismo mágico, Fantasia, Clássicos e Suspense, além de Todos. Os cartões de leitores exibem também Romance, Poesia e Ficção científica, mas esses gêneros não podem ser escolhidos como filtro. Isso limita a busca direta por afinidade.'),
('Heurística(s) violada(s)','4. Consistência e padrões; 7. Flexibilidade e eficiência de uso'),
('Local','Descobrir leitores · grupo “Filtrar leitores por gênero”.'),
('Severidade','2 · Pequeno. A busca por nome, livro ou autor continua disponível, mas o filtro por gênero não atende a todos os interesses mostrados.'),
('Sugestão de melhoria','Disponibilizar no filtro todos os gêneros usados nos perfis ou apresentar somente os gêneros disponíveis no resultado atual. Manter os nomes dos gêneros consistentes entre filtros e cartões.'),
('Evidência','O filtro visível continha os cinco gêneros listados acima. No resultado de Luísa Martins apareciam Romance, Ficção brasileira e Realismo mágico; em outros cartões apareciam Poesia e Ficção científica, sem opções equivalentes no filtro. A tela exibiu “6 leitores encontrados”.')]),
('Problema 2 · Data do sistema e encontro próximo estão defasados',[
('Atividade','T6 · Gerenciar um encontro'),
('Descrição do problema','Durante a sessão de 26/11/2026, a página inicial continuou identificando o dia como “quarta-feira, 18 de novembro” e classificou o encontro de 21 de novembro como “Próximo encontro”. Em Meus clubes, encontros de 21 e 25 de novembro também apareciam na lista de próximos. A diferença entre a data da sessão e as datas mostradas pode levar a uma decisão equivocada sobre quando participar.'),
('Heurística(s) violada(s)','1. Visibilidade do estado do sistema; 2. Correspondência entre o sistema e o mundo real'),
('Local','Início · cabeçalho de data e cartão “Próximo encontro”; Meus clubes · lista “Próximos encontros”.'),
('Severidade','3 · Grave. A informação temporal é central para planejar presença e pode fazer o leitor confiar em uma data já passada.'),
('Sugestão de melhoria','Atualizar as datas com base na data corrente do sistema e mover encontros passados para um histórico. Se o protótipo usar uma data fixa de cenário, informar essa referência de modo consistente em todas as telas.'),
('Evidência','No início, o cabeçalho exibiu “quarta-feira, 18 de novembro” e o cartão exibiu “Sáb., 21 nov. · 16h · Online” sob “Próximo encontro”. Na mesma sessão, uma publicação de teste apareceu com data “26 de nov.”. A lista Meus clubes também mostrou reuniões de 21 e 25 nov. sob “Próximos encontros”.')])]
for idx, (title, rows) in enumerate(findings):
    add_heading(title,2)
    add_table(['Campo','Registro'],rows,[1.35,4.9],header=True)
    if idx==0:
        add_visual_evidence('Figura 1. Filtros disponíveis e gêneros que aparecem nos perfis em Descobrir leitores.',r'C:\Users\kemil\Projects\Pokedex\tmp\report\evidence_filters_crop.png',5.7)
    else:
        add_visual_evidence('Figura 2. Início: o cabeçalho mostra 18 de novembro e o cartão lista 21 de novembro como próximo encontro. Avaliação realizada em 26/11/2026.',r'C:\Users\kemil\Projects\Pokedex\tmp\report\evidence_home_crop.png',5.7)
        add_visual_evidence('Figura 3. Em Meus clubes, encontros de 21 e 25 de novembro aparecem na lista Próximos encontros.',r'C:\Users\kemil\Projects\Pokedex\tmp\report\evidence_clubs_crop.png',5.7)

add_heading('Resumo da execução das tarefas',1)
tasks=[
('T1 · Personalizar o perfil','Concluída','Poesia, Olhos d’água e Conceição Evaristo ficaram visíveis após salvar; a interface confirmou “Perfil atualizado.”'),
('T2 · Encontrar um leitor','Concluída','O perfil de Luísa indicou 7 afinidades em comum; a mensagem de teste apareceu no histórico com confirmação de envio.'),
('T3 · Escolher um clube','Concluída','Os filtros combinados retornaram Órbita Literária; livro, horário e modalidade estavam visíveis; a adesão foi confirmada.'),
('T4 · Participar de uma discussão','Concluída','O texto sinalizado como spoiler ficou oculto até revelar; o comentário marcado e o novo tópico foram publicados.'),
('T5 · Descobrir e recomendar uma obra','Concluída','Olhos d’água mostrou autora, ano, páginas e sinopse; a indicação foi salva. Uma recomendação de teste foi publicada com justificativa.'),
('T6 · Gerenciar um encontro','Concluída','A presença foi confirmada e cancelada com mensagens de estado. A tentativa de sair exibiu confirmação; ao escolher “Continuar no clube”, a associação permaneceu.')]
add_table(['Tarefa','Resultado','Evidência do fluxo'],tasks,[1.55,0.9,3.8],header=True)

add_heading('Resumo dos resultados',1)
add_para('Os dois achados concentram-se em informação que orienta decisões: filtros incompletos reduzem a precisão da descoberta de leitores, e datas inconsistentes comprometem o planejamento de encontros. Nas demais tarefas, a interface apresentou estados reconhecíveis ao salvar, entrar em clube, enviar mensagem, publicar conteúdo, salvar uma indicação e cancelar presença. O teste de busca sem resultados apresentou “Nenhum leitor encontrado”, orientou tentar outro nome, livro ou gênero e ofereceu “Limpar filtros”.',11)
add_heading('Prioridades de melhoria',2)
add_bullet('Atualizar e padronizar a data do sistema e a classificação entre próximos encontros e histórico. Prioridade alta por afetar o planejamento de participação.')
add_bullet('Completar os filtros de gênero em Descobrir leitores para que correspondam aos gêneros realmente exibidos nos perfis. Prioridade média.')
add_heading('Conclusão',1)
add_para('O protótipo permitiu concluir as seis tarefas propostas com dados fictícios e apresentou retorno claro em ações importantes, como confirmação de presença, entrada em clube, salvamento e publicação. Os problemas observados não impediram a avaliação, mas a defasagem das datas pode induzir decisões erradas, e os filtros incompletos tornam a descoberta por afinidade menos eficiente. Corrigir primeiro as datas e ampliar os filtros deixaria as decisões de participação e descoberta mais confiáveis.',11)

doc.save(out)
print(out)
