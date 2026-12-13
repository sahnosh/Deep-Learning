import streamlit as st
from predict import load_model, predict

st.set_page_config(page_title="Review sentiment", page_icon="💬")
st.title("Review sentiment")
st.write("Does this review sound positive or negative?")
st.caption("BERT Tiny · English movie, product and restaurant reviews · First 62 text tokens")

@st.cache_resource
def classifier():
    return load_model()

with st.form("sentiment"):
    review = st.text_area("English review", placeholder="The food was delicious and the staff were friendly.", key="review")
    submitted = st.form_submit_button("Analyze review", key="analyze", type="primary")

if submitted:
    if not review.strip():
        st.warning("Enter a review first.")
    else:
        scores = predict(review, *classifier())
        st.subheader(max(scores, key=lambda label: scores[label]))
        for label, score in scores.items():
            st.progress(score, text=f"{label} · {score:.1%}")
        st.caption("Scores show model preference. Mixed opinions and sarcasm can be misclassified.")
