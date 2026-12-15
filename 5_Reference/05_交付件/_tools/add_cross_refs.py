# -*- coding: utf-8 -*-
"""
交叉引用增强脚本
为图表标题添加书签，文中引用添加指向书签的超链接
"""

import re
import os
from copy import deepcopy
from lxml import etree
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE_DIR = r'D:\GitHub_programe\GitHub\Guassion-Process-Experiment-Design\5_Reference\05_交付件'
INPUT_PATH = os.path.join(BASE_DIR, '毕业论文_蔡振辛_初稿v5.6.3_图版_20261214.docx')
OUTPUT_PATH = os.path.join(BASE_DIR, '毕业论文_蔡振辛_初稿v5.6.3_图版_20261214.docx')

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def add_bookmark(paragraph, bookmark_id, bookmark_name):
    """
    在段落开头添加书签
    书签范围：整个段落
    """
    p = paragraph._p
    
    # 创建 bookmarkStart
    bm_start = OxmlElement('w:bookmarkStart')
    bm_start.set(qn('w:id'), bookmark_id)
    bm_start.set(qn('w:name'), bookmark_name)
    
    # 创建 bookmarkEnd
    bm_end = OxmlElement('w:bookmarkEnd')
    bm_end.set(qn('w:id'), bookmark_id)
    
    # 在段落开头插入 bookmarkStart（在所有 run 之前）
    p.insert(0, bm_start)
    
    # 在段落末尾插入 bookmarkEnd
    p.append(bm_end)
    
    return bookmark_id


def add_internal_hyperlink(paragraph, run, bookmark_ref):
    """
    将 run 替换为指向书签的超链接
    """
    # 获取 run 的文本
    text = run.text
    
    # 创建 hyperlink 元素
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('w:anchor'), bookmark_ref)
    
    # 创建新的 run（带超链接格式）
    new_run = OxmlElement('w:r')
    
    # run properties - 超链接样式
    rPr = OxmlElement('w:rPr')
    rStyle = OxmlElement('w:rStyle')
    rStyle.set(qn('w:val'), 'Hyperlink')
    rPr.append(rStyle)
    new_run.append(rPr)
    
    # 文本
    new_text = OxmlElement('w:t')
    new_text.text = text
    new_text.set(qn('xml:space'), 'preserve')
    new_run.append(new_text)
    
    hyperlink.append(new_run)
    
    # 替换原 run
    run._r.addnext(hyperlink)
    run._r.getparent().remove(run._r)
    
    return hyperlink


def process_cross_references():
    print("=" * 60)
    print("交叉引用增强处理")
    print("=" * 60)
    
    doc = Document(INPUT_PATH)
    
    # 步骤1: 找到所有图表标题并添加书签
    print("\n步骤1: 为图表标题添加书签...")
    
    bookmark_map = {}  # ref_id -> bookmark_name
    bookmark_counter = 1000  # 从1000开始避免冲突
    
    figure_titles = []
    table_titles = []
    
    for para in doc.paragraphs:
        text = para.text.strip()
        
        # 匹配图标题：图X-X xxx（在段落开头）
        fig_match = re.match(r'^图\s*(\d+)[-－.．](\d+)', text)
        if fig_match:
            ref_id = f'图{fig_match.group(1)}-{fig_match.group(2)}'
            bookmark_name = f'Figure_{fig_match.group(1)}_{fig_match.group(2)}'
            figure_titles.append({
                'ref_id': ref_id,
                'bookmark_name': bookmark_name,
                'paragraph': para,
                'para_idx': 0
            })
        
        # 匹配表标题：表X-X xxx（在段落开头）
        tbl_match = re.match(r'^表\s*(\d+)[-－.．](\d+)', text)
        if tbl_match:
            ref_id = f'表{tbl_match.group(1)}-{tbl_match.group(2)}'
            bookmark_name = f'Table_{tbl_match.group(1)}_{tbl_match.group(2)}'
            table_titles.append({
                'ref_id': ref_id,
                'bookmark_name': bookmark_name,
                'paragraph': para,
                'para_idx': 0
            })
    
    print(f"  找到 {len(figure_titles)} 个图标题, {len(table_titles)} 个表标题")
    
    # 为每个标题添加书签
    all_titles = figure_titles + table_titles
    for title_info in all_titles:
        add_bookmark(title_info['paragraph'], str(bookmark_counter), title_info['bookmark_name'])
        bookmark_map[title_info['ref_id']] = title_info['bookmark_name']
        bookmark_counter += 1
    
    print(f"  已添加 {len(bookmark_map)} 个书签")
    
    # 步骤2: 找到文中所有图表引用并替换为超链接
    print("\n步骤2: 替换文中引用为超链接...")
    
    # 收集所有段落的 run 信息
    # 注意：python-docx 的 paragraph.runs 是动态的，需要小心处理
    refs_found = 0
    refs_replaced = 0
    
    for para in doc.paragraphs:
        full_text = para.text
        if '见' not in full_text:
            continue
        
        # 查找所有 "见图X-X" 或 "见表X-X" 模式
        # 这些引用可能跨越多个 run
        matches = list(re.finditer(r'见\s*([图表]\s*\d+[-－.．]\d+)', full_text))
        
        for match in reversed(matches):  # 反向处理避免位置偏移
            ref_text = match.group(1)
            clean_ref = re.sub(r'\s+', '', ref_text)  # 去除空格
            bookmark_name = bookmark_map.get(clean_ref)
            
            if bookmark_name:
                refs_found += 1
                
                # 找到这个引用文本在哪些 run 中
                # 简化处理：直接在整个段落文本中定位
                start_in_para = match.start(1)  # "见" 之后开始
                end_in_para = match.end()
                
                # 尝试直接在段落级别处理
                # 更稳妥的方式：找到包含引用的 run，然后替换
                target_run = None
                char_count = 0
                
                for run in para.runs:
                    run_start = char_count
                    run_end = char_count + len(run.text)
                    
                    # 检查 run 是否覆盖了我们要处理的范围
                    if run_start <= start_in_para < run_end:
                        target_run = run
                        break
                    
                    char_count = run_end
                
                if target_run:
                    # 提取 run 中对应部分的文本
                    run_text = target_run.text
                    
                    # 找出 run 内引用文本的位置
                    local_start = start_in_para - char_count
                    local_end = end_in_para - char_count
                    
                    # 简单场景：整个引用都在一个 run 内
                    if local_start >= 0 and local_end <= len(run_text):
                        before_text = run_text[:local_start]
                        link_text = run_text[local_start:local_end]
                        after_text = run_text[local_end:]
                        
                        # 修改原 run 为前置文本
                        target_run.text = before_text
                        
                        # 在后面插入超链接 run
                        # 使用 add_internal_hyperlink 的简化版本
                        hyperlink = OxmlElement('w:hyperlink')
                        hyperlink.set(qn('w:anchor'), bookmark_name)
                        
                        new_r = OxmlElement('w:r')
                        rPr = OxmlElement('w:rPr')
                        rStyle = OxmlElement('w:rStyle')
                        rStyle.set(qn('w:val'), 'Hyperlink')
                        rPr.append(rStyle)
                        new_r.append(rPr)
                        
                        new_t = OxmlElement('w:t')
                        new_t.text = link_text
                        new_t.set(qn('xml:space'), 'preserve')
                        new_r.append(new_t)
                        
                        hyperlink.append(new_r)
                        
                        # 插入到原 run 之后
                        target_run._r.addnext(hyperlink)
                        
                        # 如果有后置文本，添加新 run
                        if after_text:
                            after_run = OxmlElement('w:r')
                            after_t = OxmlElement('w:t')
                            after_t.text = after_text
                            after_t.set(qn('xml:space'), 'preserve')
                            after_run.append(after_t)
                            hyperlink.addnext(after_run)
                        
                        refs_replaced += 1
                        print(f"    替换: {link_text} -> 书签 {bookmark_name}")
    
    print(f"\n  找到 {refs_found} 处引用, 成功替换 {refs_replaced} 处")
    
    # 步骤3: 保存
    doc.save(OUTPUT_PATH)
    print(f"\n✅ 已保存: {OUTPUT_PATH}")
    print("\n注意：请在 Word/WPS 中打开文档，Ctrl+点击超链接测试跳转功能。")


if __name__ == '__main__':
    process_cross_references()
