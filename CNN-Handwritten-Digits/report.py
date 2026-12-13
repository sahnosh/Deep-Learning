"""Build the offline test-set explorer and static preview."""
from digits import ROOT, data, predict
import torch
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

torch.set_num_threads(3)
_, (x, y) = data()
p = predict(x)
score, pred = p.max(1)
metrics = json.loads((ROOT / "metrics.json").read_text())
assert metrics["correct"] == int((pred == y).sum())
fig, axes = plt.subplots(2, 5, figsize=(10, 4.7), facecolor="#f5f8fa")
fig.suptitle(f"Handwritten digits    /    {metrics['accuracy']:.2%} test accuracy", size=17, weight="bold")
for ax, i in zip(axes.flat, range(10)):
    ax.imshow(x[i, 0], cmap="gray", interpolation="nearest", vmin=0, vmax=1)
    ax.set_axis_off()
    ax.set_title(f"True {y[i]}   /   CNN {pred[i]}", fontsize=10,
                 color="#03695e" if y[i] == pred[i] else "#bb3423")
fig.subplots_adjust(top=.81,bottom=.05,hspace=.39,wspace=.16,left=.03,right=.97)
fig.savefig(ROOT / "preview.png", dpi=120)
rows = [[int(y[i]), int(pred[i]), round(float(score[i])*100, 2),
         (x[i].flatten()*16).int().tolist()] for i in range(len(y))]
page = (ROOT / "template.html").read_text(encoding="utf8")
(ROOT / "Explore.html").write_text(page.replace("/*DATA*/[]", json.dumps(rows, separators=(",",":"))),encoding="utf8")
