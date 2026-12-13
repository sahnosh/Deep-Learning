import os
import asyncio
from pathlib import Path
import nbformat as nb
from nbclient import NotebookClient

root=Path(__file__).resolve().parent
os.chdir(root)
os.environ['IPYTHONDIR']=str(root/'data/ipython')
os.environ['JUPYTER_RUNTIME_DIR']=str(root/'data/runtime')
if os.name=='nt':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
m,c=nb.v4.new_markdown_cell,nb.v4.new_code_cell
book=nb.v4.new_notebook(metadata={'kernelspec':dict(name='python3',display_name='Python 3',language='python')},cells=[
m("""# Qalam · Recognizing Persian letters
We classify one letter at a time with a three-block CNN. This study uses 33 writers from [MPHD](https://doi.org/10.5281/zenodo.22659290). Positional variants share a label. The model distinguishes **ا** and **آ**."""),
c("""import torch, json
from letters import ROOT, ALPHABET, load_model
from train import dataset, evaluate
model = load_model()
(train, val, test), counts = dataset()
print('Writers per split:', counts)
print('Handwritten samples:', [len(y) for _,y in (train,val,test)])
print('Classes:', ' '.join(ALPHABET))
print('Parameters:',sum(p.numel() for p in model.parameters()))"""),
m("""## Training and validation
The 25 training writers contributed 1,525 examples. We added 462 printed glyphs during training. Four separate writers supplied validation data. [Training code](train.py) uses affine augmentation, AdamW and a cosine learning-rate schedule. We select the checkpoint by minimum validation loss."""),
c("""%matplotlib inline
import matplotlib.pyplot as plt
report=json.loads((ROOT/'metrics.json').read_text())
epochs, loss, acc=zip(*report['history'])
fig,axes=plt.subplots(1,2,figsize=(9,3),layout='constrained')
for ax, values, title in zip(axes,[loss,acc],['Validation loss','Validation accuracy']):
    ax.plot(epochs,values,color='#5540bc')
    ax.axvline(report['best_epoch'],color='#15866e',linestyle='--')
    ax.set(title=title,xlabel='Epoch')
plt.show()"""),
m("""## Evaluate the saved checkpoint
These 244 images came from four other writers. The ten examples below show actual model inputs, with the true letter on the left of each title and the prediction on the right. A small writer sample limits generalization."""),
c("""x,y=test
_,pred=evaluate(model,x,y)
correct=int((pred==y).sum())
assert correct==report['correct']
print(f'{correct}/{len(y)} correct ({correct/len(y):.2%})')
fig,axes=plt.subplots(2,5,figsize=(9,4),layout='constrained')
for i,ax in zip([5,13,22,26,30,35,42,45,53,60],axes.flat):
    ax.imshow(x[i,0],cmap='gray',interpolation='nearest')
    ax.set_title(f'{ALPHABET[y[i]]}   →   {ALPHABET[pred[i]]}',color='#087763' if y[i]==pred[i] else '#b53526',size=16)
    ax.axis('off')
plt.show()"""),
m("""## Misclassifications
The following pairs are ordered by frequency. Inspect dot placement when characters have similar outlines."""),
c("""from collections import Counter
errors=Counter((ALPHABET[a],ALPHABET[b]) for a,b in zip(y,pred) if a!=b)
print('Actual | Predicted | Count')
for (actual,guess),count in errors.most_common(8):
    print(actual,'|',guess,'|',count)""")])
NotebookClient(book,timeout=120,shutdown_kernel='immediate').execute()
nb.write(book,'CNN_Persian_Letters.ipynb')
