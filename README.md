# Throne of Fluff — It Was Like That When I Sat Down

[![Competition](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/c/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![Rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/didinska21/golden-deny-1215c/rank.svg)](https://make.fun/c/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![Reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/didinska21/golden-deny-1215c/reward.svg)](https://make.fun/c/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

An entry for [Deny Everything: The Golden Retriever Sofa Cushion Contest](https://make.fun/c/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f).

A golden retriever sits enthroned in the middle of a teal sofa whose
centre cushion has exploded. The two deflated cushion halves gape open
beside him, the back cushion is burst behind his head, and fibrous
stuffing forms a halo and crown, drifts across the floor, and clings to
his ears and nose. One paw crosses over the other, pinning a scrap of
torn fabric. His eyes are half-lidded and slid sideways, one brow
raised, mouth curled into a smirk: it was like that when he sat down.

## Running it

`python3 main.py` draws the cartoon from scratch with Pillow at double
resolution and downscales it to a deterministic 1024×1024 PNG at
`/output/entry.png`. Every stuffing tuft is generated from a fixed seed
as overlapping wobbly lobes with loose fibre strokes, so the fluff
reads as torn cushion filling rather than clean cartoon clouds, and
the output bytes are identical on every run.
