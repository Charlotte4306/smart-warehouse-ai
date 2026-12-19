"""Render the two benchmark charts from summary.csv using only the standard library."""
import csv
from pathlib import Path
from xml.etree import ElementTree as ET

TEAM = Path(__file__).resolve().parents[1]
COLORS = {'A*': '#4265a9', 'MDP': '#007969', 'Q-learning': '#b6531b'}


def chart(rows, title, path):
    svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', viewBox='0 0 900 500',
                     fill='#182d46')
    svg.set('font-family', 'Arial, sans-serif')
    ET.SubElement(svg, 'title').text = title

    def rect(x, y, w, h, color):
        ET.SubElement(svg, 'rect', x=str(x), y=str(y), width=str(w), height=str(h), fill=color)

    def label(x, y, value, size=16, anchor='start', bold=False):
        ET.SubElement(svg, 'text', x=str(x), y=str(y), **{
            'font-size': str(size), 'text-anchor': anchor,
            'font-weight': 'bold' if bold else 'normal'}).text = value

    rect(0, 0, 900, 500, '#ffffff')
    label(24, 37, title, 24, bold=True)
    for x, text in [(24, 'Slip'), (102, 'Tác tử'), (226, 'Reward trung bình'),
                    (672, 'Thành công'), (802, 'Bước TB')]:
        label(x, 74, text, 15, bold=True)
    # Fixed scale on both charts so bars remain comparable across datasets.
    zero, scale = 392, 16
    for i, slip in enumerate(sorted({r['slip'] for r in rows}, key=float)):
        top = 88 + 126 * i
        rect(16, top, 868, 120, '#f2f6fa' if i % 2 == 0 else '#fafbfd')
        label(30, top + 65, slip, bold=True)
        rect(zero, top + 6, 1, 108, '#8396aa')
        group = {r['agent']: r for r in rows if r['slip'] == slip}
        for j, (agent, color) in enumerate(COLORS.items()):
            r = group[agent]
            y = top + 24 + j * 36
            width = float(r['mean_reward']) * scale
            label(102, y + 5, agent)
            rect(zero + min(0, width), y - 8, abs(width), 16, color)
            label(650, y + 5, r['mean_reward'], anchor='end')
            label(718, y + 5, r['successes'] + '/' + r['episodes'], anchor='middle')
            label(861, y + 5, f"{float(r['mean_steps']):.2f}", anchor='end')
    label(24, 486, 'Vạch dọc là mốc 0 điểm. Số bước trung bình tính cả lượt hết hạn.', 14)
    path.parent.mkdir(exist_ok=True)
    ET.indent(svg)
    ET.ElementTree(svg).write(path, encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    with (TEAM / 'results/summary.csv').open(encoding='utf8') as f:
        data = list(csv.DictReader(f))
    for key, name in [('official', '3 bản đồ gốc'), ('custom', '10 bản đồ bổ sung')]:
        chart([r for r in data if r['dataset'] == key], 'So sánh ba tác tử trên ' + name,
              TEAM / 'figures' / (key + '.svg'))
