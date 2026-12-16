"""Helper for the msvc-ltcg workflow (gemmi issue #489).

ltcg489.py patch VARIANT   edit symmetry.hpp for the given variant
ltcg489.py check           compare the number of cell images with the group order
"""
import sys

HEADER = 'include/gemmi/symmetry.hpp'
TRANSLATED = (
    '{ return Op(*this).translate(a); }',
    '{ Op r = *this; r.translate(a); return r; }')
ITER = (
    'return gops.sym_ops.at(n_sym).translated(gops.cen_ops.at(n_cen)).wrap();',
    'Op r = gops.sym_ops.at(n_sym); r.translate(gops.cen_ops.at(n_cen)); r.wrap(); return r;')
VARIANTS = {
    'base': [],
    'ipo-off': [],
    'translated': [TRANSLATED],
    'translated-iter': [TRANSLATED, ITER],
}

def patch(variant):
    with open(HEADER, encoding='utf-8') as f:
        text = f.read()
    for old, new in VARIANTS[variant]:
        if text.count(old) != 1:
            sys.exit('expected exactly one occurrence of: ' + old)
        text = text.replace(old, new)
    with open(HEADER, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)

def check():
    import gemmi
    bad = 0
    for hm in ['P 1 2 1', 'C 1 2 1', 'I 2 2 2', 'F 2 2 2', 'R 3 :H']:
        st = gemmi.SmallStructure()
        st.cell = gemmi.UnitCell(40, 40, 42, 90, 90, 120 if hm[0] == 'R' else 90)
        st.spacegroup_hm = hm
        st.determine_and_set_spacegroup('2')
        expected = len(list(st.spacegroup.operations())) - 1
        ok = len(st.cell.images) == expected
        bad += not ok
        print(f'{hm}: {len(st.cell.images)} images, expected {expected}',
              'ok' if ok else 'WRONG')
    sys.exit(1 if bad else 0)

if sys.argv[1] == 'patch':
    patch(sys.argv[2])
else:
    check()
