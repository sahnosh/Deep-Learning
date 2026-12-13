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
from persian import DIGITS, prepare_image, load_model, predict as classify

original, tile = prepare_image(ROOT / "example_5.png")
scores = classify(load_model(), tile)
best = max(range(10), key=scores.__getitem__)
fig = plt.figure(figsize=(10, 3.8), facecolor="#f1f6f6")
ink, teal = "#142e43", "#09695e"
fig.text(.05, .86, "Persian handwritten digit recognition", size=20, weight="bold", color=ink)
fig.text(.05, .765, "Hoda test sample   /   True label: ۵ (five)", size=12, color=teal)
for left, image, label in [(.05, original, "Handwriting"), (.365, tile, "CNN input  ·  22 × 22")]:
    ax = fig.add_axes([left,.18,.24,.51])
    ax.imshow(image, cmap="gray", interpolation="nearest")
    ax.set_axis_off()
    fig.text(left+.12,.075,label,ha="center",color=ink,size=12)
fig.text(.80,.46,DIGITS[best],size=92,ha="center",va="center",color=teal,weight="bold")
fig.text(.80,.21, f"Model score: {scores[best]:.2%}" if scores[best]<.9999 else "Model score > 99.99%",
         ha="center",size=11,color=teal)
fig.text(.80,.075,"Prediction",ha="center",size=12,color=ink)
fig.savefig(ROOT / "preview.png", dpi=130)
rows = [[int(y[i]), int(pred[i]), round(float(score[i])*100, 2),
         (x[i].flatten()*16).int().tolist()] for i in range(len(y))]
page = (ROOT / "template.html").read_text(encoding="utf8")
(ROOT / "Explore.html").write_text(page.replace("/*DATA*/[]", json.dumps(rows, separators=(",",":"))),encoding="utf8")
