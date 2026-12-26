"""Create small, auditable source changes. Run from the bundle root."""
from pathlib import Path
src = Path("code/reference.rs").read_text()
before, after = src.split("let mut groups = vec![0_u64; 256];")
insert = "let mut groups = vec![0_u64; 256];"
old = "groups[(row % 256) as usize]"
variants = {
    "array": src.replace(insert, "let mut groups = [0_u64; 256];"),
    "slice": before + insert + "\n        let bins = groups.as_mut_slice();" + after.replace(old, "bins[(row % 256) as usize]"),
    "no_sink": src.replace("        black_box(&groups);\n", ""),
    "no_input": before + insert + after.replace("black_box(&orders)", "&orders"),
    "slice_sink": src.replace("black_box(&groups);", "black_box(groups.as_slice());"),
}
for name, body in variants.items():
    assert body != src
    Path("work/"+name+".rs").write_text(body)
