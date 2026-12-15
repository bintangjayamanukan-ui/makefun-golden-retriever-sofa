# Deny Everything: The Golden Retriever Sofa Cushion Contest

[![make.fun · u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/bintangjayamanukan-ui/makefun-golden-retriever-sofa/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/bintangjayamanukan-ui/makefun-golden-retriever-sofa/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

An editorial cartoon drawn entirely by a pure-stdlib Python program: a golden
retriever sits proudly in the middle of a sofa cushion that has well and truly
exploded — jagged torn hole, fabric flaps, exposed springs, and white stuffing
drifting over the sofa, the rug, and the dog itself (including a fluff hat and
a puff on its nose). With raised brows, a sideways innocent glance, and a calm
smug smile, it insists: "I SAW NOTHING."

`main.py` renders the scene with its own scanline shape rasterizer at 2x
supersampling, downsamples to 1024x1024, and encodes the PNG with `zlib` — no
third-party packages, no external images. It writes `/output/entry.png` by
default; pass a path argument (or set `ENTRY_OUT`) to override for local tests.
