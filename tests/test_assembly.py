"""Which file each instance is built from: no SolidWorks."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "vibe-modelling-skill" / "scripts"))
pytest.importorskip("pythoncom")
pytest.importorskip("PIL")
import assembly  # noqa: E402
import lint_spec  # noqa: E402

SPEC = """ASSEMBLY: engine v1 · ground frame · units mm · file toy-engine-v1
COMPONENTS:
  frame = frame v1
  rod = rod v2
  bearing = 608-2RS, bought
"""


def files(folder, text, *names):
    for name in names:
        (folder / f"{name}.SLDPRT").touch()
    found, errors = assembly.part_files(lint_spec.read_assembly(text)[0], folder)
    return {i: p.stem for i, p in found.items()}, " | ".join(errors)


def test_parts_and_bought_parts_are_found_by_name(tmp_path):
    found, errors = files(tmp_path, SPEC, "toy-frame-v1", "toy-rod-v1", "toy-rod-v2", "toy-connecting-rod-v2", "608-2RS")
    assert found == {"frame": "toy-frame-v1", "rod": "toy-rod-v2", "bearing": "608-2RS"} and errors == ""


def test_a_missing_part_is_named_and_a_similar_one_is_not_used(tmp_path):
    found, errors = files(tmp_path, SPEC, "toy-frame-v1", "toy-connecting-rod-v2")
    assert found == {"frame": "toy-frame-v1"}
    assert "rod v2: no file" in errors and "bought part 608-2RS: no file, need 608-2RS.SLDPRT" in errors


def test_the_ground_instance_comes_first_of_its_part(tmp_path):
    text = SPEC.replace("  frame = frame v1\n", "  lid = frame v1\n  frame = frame v1\n")
    assert "list frame before lid" in files(tmp_path, text, "toy-frame-v1", "toy-rod-v2", "608-2RS")[1]
