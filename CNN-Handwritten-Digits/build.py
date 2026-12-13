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
m("""# Handwritten digit recognition with a small CNN
We classify 8 × 8 grayscale images into ten digits using PyTorch. The UCI Optical Recognition of Handwritten Digits dataset provides separate training and test files. Each input pixel is a block count from 0 to 16, scaled to [0, 1]."""),
c("""import torch, json
from digits import data, network, train, evaluate, predict, ROOT
torch.set_num_threads(3)
(x, y), (xt, yt) = data()
print('Train:', x.shape, 'Test:', xt.shape)
assert set(y.tolist()) == set(yt.tolist()) == set(range(10))"""),
m("""## Model and training
A 3 × 3 convolution learns local strokes. Max pooling reduces each feature map to 4 × 4. A second convolution combines features before classification. See [digits.py](digits.py) for implementation. Enable retraining to replace the saved weights and metrics. Training uses 15 epochs, cross-entropy and Adam with a learning rate of 0.002."""),
c("""print(network())
RETRAIN = False
if RETRAIN:
    losses = train(x, y)
    evaluate(xt, yt, losses)
metrics = json.loads((ROOT/'metrics.json').read_text())"""),
m("""## Evaluate the saved model
Rows show true labels and columns show predicted labels. The diagonal counts correct predictions."""),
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
m("## Inspect mistakes\nThese are the first five incorrect predictions in test order. A high score can still accompany a wrong answer."),
c("""fig, axes = plt.subplots(1,5,figsize=(10,2.5))
for ax, i in zip(axes, (labels!=yt).nonzero().flatten()[:5]):
    ax.imshow(xt[i,0], cmap='gray', interpolation='nearest')
    ax.set_title(f'{yt[i]} read as {labels[i]}')
    ax.axis('off')
plt.show()""")])
NotebookClient(book,timeout=120,shutdown_kernel="immediate").execute()
nb.write(book,'CNN_Handwritten_Digits.ipynb')
