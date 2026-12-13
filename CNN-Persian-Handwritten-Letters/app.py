"""Local handwriting studio. Only the selected image is sent to local Python."""
import base64
from io import BytesIO
import streamlit as st
from letters import ALPHABET, ROOT, read_image, classify, load_model

st.set_page_config(page_title="قلم | تشخیص حروف فارسی",page_icon="✒️",layout="wide")


@st.cache_resource
def classifier():
    return load_model()


def analyze(payload):
    if not payload:
        return {}
    if not isinstance(payload,str) or len(payload)>14_000_000:
        return {"error":"عکس باید کوچک‌تر از ۱۰ مگابایت باشد."}
    try:
        raw=base64.b64decode(payload,validate=True)
        if len(raw)>10485760:
            return {"error":"عکس باید کوچک‌تر از ۱۰ مگابایت باشد."}
        _,tile=read_image(BytesIO(raw))
    except (ValueError, OSError, SyntaxError, OverflowError) as err:
        msg=str(err)
        return {"error": msg if msg.startswith(("حرف","تصویر","اندازه","لطفاً")) else "عکس خوانده نشد. یک تصویر دیگر انتخاب کنید."}
    scores=classify(classifier(),tile)
    buf=BytesIO()
    tile.save(buf,format="PNG")
    return {"tile":base64.b64encode(buf.getvalue()).decode(),
            "top":[[ALPHABET[i],scores[i]] for i in sorted(range(len(scores)),key=scores.__getitem__,reverse=True)[:3]]}


def asset(name):
    return (ROOT/name).read_text(encoding="utf8")


studio=st.components.v2.component("letter_studio",html=asset("studio.html"),
                                   css=asset("studio.css"),js=asset("studio.js"))
state=st.session_state.get("letter_input",{}).get("request") or {}
result=analyze(state.get("image"))
studio(key="letter_input",data=dict(**result,alphabet=ALPHABET,serial=state.get("serial")),
       on_request_change=lambda: None)
