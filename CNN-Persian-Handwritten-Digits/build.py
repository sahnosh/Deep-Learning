import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
os.environ["IPYTHONDIR"] = str(Path("data/ipython").resolve())
os.environ["JUPYTER_RUNTIME_DIR"] = str(Path("data/runtime").resolve())
import asyncio
if os.name == "nt":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
import nbformat as nb
from nbclient import NotebookClient
m,c=nb.v4.new_markdown_cell,nb.v4.new_code_cell
book=nb.v4.new_notebook(metadata={'kernelspec':dict(name='python3',display_name='Python 3',language='python')},cells=[
m("""# Persian handwritten digit recognition
The [Persian digit reader](app.py) classifies a single handwritten digit from ۰ to ۹. This example runs the Hoda checkpoint on a handwritten **۵** (five). The input is cropped, scaled and centered on a 22 × 22 grid."""),
c("""from persian import ROOT, DIGITS, load_model, prepare_image, predict as classify
from IPython.display import display
original, tile = prepare_image(ROOT / 'example_5.png')
scores = classify(load_model(), tile)
best = max(range(10), key=scores.__getitem__)
display(original)
print('True label: ۵   Prediction:', DIGITS[best])"""),
m("""## Separate experiment with UCI digits
The remaining cells use a different CNN trained on Western digits. Each 8 × 8 grayscale image contains pixel counts from 0 to 16. Dividing by 16 scales them to [0, 1]. Training and test images come from separate files."""),
c("""import torch, json
from digits import data, network, train, evaluate, predict, ROOT
torch.set_num_threads(3)
(x, y), (xt, yt) = data()
print('Train:', x.shape, 'Test:', xt.shape)
assert set(y.tolist()) == set(yt.tolist()) == set(range(10))"""),
m("""## Architecture and training
The first convolution detects local strokes. Max pooling reduces the feature maps to 4 × 4, and a second convolution combines these features. [Training](digits.py) uses cross-entropy and Adam with a learning rate of 0.002 for 15 epochs. Set `RETRAIN` to `True` to overwrite the UCI weights and metrics."""),
c("""print(network())
RETRAIN = False
if RETRAIN:
    losses = train(x, y)
    evaluate(xt, yt, losses)
metrics = json.loads((ROOT/'metrics.json').read_text())"""),
m("""## Evaluate the saved UCI model
The left plot shows training loss. In the confusion matrix, rows represent true digits and columns show predictions. The diagonal counts correct predictions."""),
c("""scores = predict(xt)
labels = scores.argmax(1)
cm = torch.bincount(10*yt+labels, minlength=100).reshape(10,10)
assert cm.tolist() == metrics['confusion_matrix']
print(f'Correct: {int(cm.trace())}/{len(yt)} ({int(cm.trace())/len(yt):.2%})')"""),
c("""%matplotlib inline
import matplotlib.pyplot as plt
fig, (a,b) = plt.subplots(1,2,figsize=(10,4),layout='constrained')
a.plot(range(1,16),metrics['train_loss'],'o-',color='teal')
a.set(xlabel='Epoch',ylabel='Cross-entropy',title='Training loss')
b.imshow(cm,cmap='Blues')
b.set(xticks=range(10),yticks=range(10),xlabel='Prediction',ylabel='Actual',title='Test confusion matrix')
for i,j in (cm>0).nonzero().tolist():
    b.text(j,i,int(cm[i,j]),ha='center',va='center',fontsize=8,color='white' if cm[i,j]>95 else 'black')
plt.show()"""),
m("## Inspect errors\n\nThese are the first five mistakes in test order. The first digit in each title is the true label, followed by the prediction."),
c("""fig, axes = plt.subplots(1,5,figsize=(10,2.5))
for ax, i in zip(axes, (labels!=yt).nonzero().flatten()[:5]):
    ax.imshow(xt[i,0], cmap='gray', interpolation='nearest')
    ax.set_title(f'{yt[i]} read as {labels[i]}')
    ax.axis('off')
plt.show()""")])
NotebookClient(book,timeout=120,shutdown_kernel="immediate").execute()
nb.write(book,'CNN_Handwritten_Digits.ipynb')
