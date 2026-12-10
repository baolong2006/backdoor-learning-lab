"""Generate the LaTeX report source from the reviewed Markdown report."""
import re
import subprocess
import tempfile
from pathlib import Path


DIAGRAM = r'''```{=latex}
\begin{center}
\begin{tikzpicture}[node distance=7mm, every node/.style={font=\small,align=center}, box/.style={draw,rounded corners,minimum width=38mm,minimum height=8mm}]
\node[box] (data) {GTSRB train};
\node[box,below=of data] (split) {Chia theo track};
\node[box,below left=of split] (train) {Train: clean / attack};
\node[box,below right=of split] (hold) {Validation / defense};
\node[box,below=20mm of split] (select) {Chọn checkpoint theo validation};
\node[box,below=of select] (test) {Test sạch / trigger: CA, ASR};
\draw[->] (data) -- (split); \draw[->] (split) -- (train); \draw[->] (split) -- (hold);
\draw[->] (train) -- (select); \draw[->] (hold) -- (select); \draw[->] (select) -- (test);
\end{tikzpicture}
\end{center}
```'''


def main():
    root = Path(__file__).resolve().parents[1]
    report = root / 'reports' / 'draft.md'
    text = report.read_text(encoding='utf8')
    title = '# Nghiên cứu BadNets và clean fine-tuning trên GTSRB\n'
    if not text.startswith(title):
        raise ValueError('unexpected report title')
    text = text[len(title):].replace('](ca-asr-4x4.svg)', '](ca-asr-4x4.pdf)')
    text, count = re.subn(r'```mermaid\n.*?\n```', lambda _: DIAGRAM, text, flags=re.S)
    if count != 1:
        raise ValueError('expected one research workflow diagram')
    with tempfile.TemporaryDirectory() as tmp:
        source, header = Path(tmp) / 'report.md', Path(tmp) / 'header.tex'
        source.write_text(text, encoding='utf8')
        header.write_text('\\usepackage{tikz}\n\\usetikzlibrary{positioning}\n', encoding='utf8')
        subprocess.run([
            'pandoc', str(source), '-f', 'markdown+raw_tex+tex_math_dollars', '-t', 'latex', '-s',
            '--toc', '--toc-depth=2', '--shift-heading-level-by=-1', '--top-level-division=chapter',
            '--metadata', 'title=Nghiên cứu BadNets và clean fine-tuning trên GTSRB',
            '-V', 'mainfont=Noto Serif', '-V', 'geometry:margin=2.5cm', '-V', 'fontsize=11pt',
            '-H', str(header), '-o', str(root / 'reports' / 'baocao.tex')
        ], check=True, cwd=root)


if __name__ == '__main__':
    main()
