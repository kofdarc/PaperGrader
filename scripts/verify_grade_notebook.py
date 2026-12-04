"""Execute every notebook cell in an embedded IPython session and save outputs.

Avoids requiring a globally registered Jupyter kernel. Colab uses a normal kernel.
"""
import base64
from pathlib import Path

import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output

path = Path('notebooks/PaperRanker_grade_analytics.ipynb')
notebook = nbformat.read(path, as_version=4)
nbformat.validate(notebook)
class VerificationShell(InteractiveShell):
    def enable_gui(self, gui=None):
        # Inline figures need no GUI event loop in this embedded session.
        if gui not in (None, 'inline'):
            raise RuntimeError(f'Unsupported verification GUI: {gui}')


shell = VerificationShell.instance()
figures = Path('artifacts/analytics/figures')
figures.mkdir(parents=True, exist_ok=True)
count = 0
for i, cell in enumerate(notebook.cells):
    if cell.cell_type != 'code':
        continue
    with capture_output() as captured:
        result = shell.run_cell(cell.source, store_history=True)
    if result.error_before_exec or result.error_in_exec:
        print(captured.stdout)
        print(captured.stderr)
        raise RuntimeError(f'Notebook cell {i} failed') from (result.error_before_exec or result.error_in_exec)
    outputs = []
    if captured.stdout:
        outputs.append(nbformat.v4.new_output('stream', name='stdout', text=captured.stdout))
    if captured.stderr:
        outputs.append(nbformat.v4.new_output('stream', name='stderr', text=captured.stderr))
    for item in captured.outputs:
        outputs.append(nbformat.v4.new_output('display_data', data=item.data, metadata=item.metadata))
        if 'image/png' in item.data:
            count += 1
            (figures / f'figure-{count:02d}.png').write_bytes(base64.b64decode(item.data['image/png']))
    cell.outputs = outputs
    cell.execution_count = shell.execution_count - 1
    print(f'Cell {i}: OK ({len(outputs)} outputs)')
nbformat.validate(notebook)
nbformat.write(notebook, path)
assert count >= 5, f'Expected analytic figures, found {count}'
print(f'Validated notebook with {count} rendered figures.')
