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
m("""# تشخیص ارقام دست‌نویس با شبکهٔ عصبی کانولوشنی
این نوت‌بوک بخش آموزشی پروژه را با ارقام لاتین مجموعهٔ UCI بررسی می‌کند. برای تشخیص ارقام فارسی، برنامهٔ [رقم‌خوان فارسی](app.py) از مدل جداگانهٔ هدی استفاده می‌کند.

تصاویر خاکستری ۸ × ۸ پیکسل دارند. مقدار هر پیکسل از ۰ تا ۱۶ است و با تقسیم بر ۱۶ به بازهٔ صفر تا یک تبدیل می‌شود. داده‌های آموزش و آزمون در دو فایل جداگانه قرار دارند."""),
c("""import torch, json
from digits import data, network, train, evaluate, predict, ROOT
torch.set_num_threads(3)
(x, y), (xt, yt) = data()
print('Train:', x.shape, 'Test:', xt.shape)
assert set(y.tolist()) == set(yt.tolist()) == set(range(10))"""),
m("""## معماری و آموزش مدل
لایهٔ کانولوشن اول با فیلترهای ۳ × ۳ بخش‌های کوچک خطوط را تشخیص می‌دهد. لایهٔ بیشینه‌گیری اندازهٔ هر نقشهٔ ویژگی را به ۴ × ۴ کاهش می‌دهد. لایهٔ کانولوشن دوم ویژگی‌ها را ترکیب می‌کند تا مدل بتواند رقم را تشخیص دهد.

در [کد آموزش](digits.py) از تابع زیان آنتروپی متقاطع و بهینه‌ساز Adam با نرخ یادگیری ۰٫۰۰۲ برای ۱۵ دور استفاده شده است. اگر مقدار `RETRAIN` را به `True` تغییر دهید، مدل و نتایج ذخیره‌شده جایگزین می‌شوند."""),
c("""print(network())
RETRAIN = False
if RETRAIN:
    losses = train(x, y)
    evaluate(xt, yt, losses)
metrics = json.loads((ROOT/'metrics.json').read_text())"""),
m("""## ارزیابی مدل ذخیره‌شده
نمودار سمت چپ کاهش خطای آموزش را نشان می‌دهد. در ماتریس سمت راست، هر سطر رقم واقعی و هر ستون پیش‌بینی مدل است. خانه‌های قطر اصلی تعداد پیش‌بینی‌های درست را نشان می‌دهند."""),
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
m("## بررسی خطاها\n\nدر این بخش پنج مورد نخست از پیش‌بینی‌های اشتباه را می‌بینید. در عنوان هر تصویر، رقم اول مقدار واقعی و رقم دوم پیش‌بینی مدل است."),
c("""fig, axes = plt.subplots(1,5,figsize=(10,2.5))
for ax, i in zip(axes, (labels!=yt).nonzero().flatten()[:5]):
    ax.imshow(xt[i,0], cmap='gray', interpolation='nearest')
    ax.set_title(f'{yt[i]} read as {labels[i]}')
    ax.axis('off')
plt.show()""")])
NotebookClient(book,timeout=120,shutdown_kernel="immediate").execute()
nb.write(book,'CNN_Handwritten_Digits.ipynb')
