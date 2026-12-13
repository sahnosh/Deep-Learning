import streamlit as st
from PIL import Image
from persian import DIGITS, load_model, predict, prepare_image

st.set_page_config(page_title="تشخیص رقم فارسی",page_icon="✍️")
st.title("تشخیص رقم دست‌نویس فارسی")
st.write("یک رقم فارسی از ۰ تا ۹ را با قلم پررنگ روی کاغذ سفید بنویسید. عکس را دور همان رقم برش دهید و انتخاب کنید.")
st.caption("هر عکس فقط یک رقم · بدون کلمه، خطوط دفتر یا شمارهٔ چندرقمی")

@st.cache_resource
def classifier():
    return load_model()

file = st.file_uploader("عکس دست‌نویس", type=["png","jpg","jpeg","webp","bmp"],max_upload_size=10)
if file is not None:
    try:
        original, tile = prepare_image(file)
    except ValueError as exc:
        st.warning(str(exc))
        st.stop()
    except (OSError, Image.DecompressionBombError, SyntaxError):
        st.error("تصویر خوانده نشد. یک فایل سالم PNG یا JPG انتخاب کنید.")
        st.stop()
    scores = predict(classifier(),tile)
    order = sorted(range(10),key=lambda i:scores[i],reverse=True)
    first = order[0]
    st.header(f"رقم پیش‌بینی‌شده   {DIGITS[first]}")
    st.progress(scores[first],text=f"امتیاز مدل  {scores[first]:.1%}")
    if scores[first]<.75:
        st.warning("نتیجه نامطمئن است. عکس واضح‌تری را امتحان کنید.")
    left,right = st.columns(2)
    left.image(original,caption="تصویر شما",width=190)
    right.image(tile.resize((176,176),Image.Resampling.NEAREST),caption="ورودی مدل",width=176)
    with st.expander("سه پیش‌بینی اول"):
        for i in order[:3]:
            st.progress(scores[i],text=f"{DIGITS[i]}  ·  {scores[i]:.2%}")
    st.caption("امتیاز بالا تضمین درستی نیست. اگر تصویر سمت راست حاشیه یا لکه دارد، عکس را دوباره برش دهید.")
st.caption("پردازش روی همین کامپیوتر انجام می‌شود. برنامه عکس شما را در پوشهٔ پروژه ذخیره نمی‌کند.")
