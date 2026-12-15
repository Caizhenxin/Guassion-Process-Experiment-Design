# -*- coding: utf-8 -*-
from docx import Document
from lxml import etree
from docx.oxml.ns import qn

doc = Document(r'D:\GitHub_programe\GitHub\Guassion-Process-Experiment-Design\5_Reference\05_交付件\毕业论文_蔡振辛_初稿v5.6.1_图版_20261212.docx')

table = doc.tables[0]
cell = table.rows[0].cells[0]

tc = cell._tc
tcPr = tc.find(qn('w:tcPr'))
print('当前单元格属性:')
if tcPr is not None:
    print(etree.tostring(tcPr, encoding='unicode')[:500])
else:
    print('无 tcPr')

print('\n测试添加边框...')

# 创建三线表边框
# 清除所有现有边框，然后设置需要的
def set_cell_borders(cell, borders_config):
    """
    borders_config: dict like {'top': True, 'bottom': True, 'left': False, 'right': False}
    """
    tc = cell._tc
    tcPr = tc.find(qn('w:tcPr'))
    if tcPr is None:
        tcPr = etree.SubElement(tc, qn('w:tcPr'))
    
    # 移除现有 tcBorders
    for existing in tcPr.findall(qn('w:tcBorders')):
        tcPr.remove(existing)
    
    # 创建新的 tcBorders
    tcBorders = etree.SubElement(tcPr, qn('w:tcBorders'))
    
    border_defs = {
        'top': 'top',
        'bottom': 'bottom', 
        'left': 'left',
        'right': 'right',
        'insideH': 'insideH',
        'insideV': 'insideV',
        'tl2br': 'tl2br',
        'tr2bl': 'tr2bl'
    }
    
    for key, elem_name in border_defs.items():
        border = etree.SubElement(tcBorders, qn(f'w:{elem_name}'))
        if borders_config.get(key, False):
            border.set(qn('w:val'), 'single')
            border.set(qn('w:sz'), '4')
            border.set(qn('w:color'), '000000')
        else:
            border.set(qn('w:val'), 'nil')
            border.set(qn('w:sz'), '0')
            border.set(qn('w:color'), 'auto')

# 测试：首行 - top + bottom
set_cell_borders(cell, {'top': True, 'bottom': True, 'left': False, 'right': False})

tcPr = tc.find(qn('w:tcPr'))
print('\n修改后单元格属性:')
print(etree.tostring(tcPr, encoding='unicode')[:800])

print('\n测试完成！')
