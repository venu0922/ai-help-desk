import os
import sqlite3

import streamlit as st

from helpdesk import DEFAULT_MODEL, analyze_ticket, load_faq
from review_queue import enqueue, mark_reviewed, open_tickets

EXAMPLES = {
    "Track a shipment": "Where is my package? I haven't received a tracking number.",
    "Download an invoice": "Can I download a receipt for my completed order?",
    "Needs review": "Could you emboss my initials on the notebook?",
}


def load_example(ticket):
    st.session_state.ticket = ticket
    st.session_state.pop("last_result", None)


def show_workspace(articles):
    with st.container(border=True):
        st.subheader("New support ticket")
        st.caption("Try a sample ticket")
        sample_columns = st.columns(len(EXAMPLES))
        for column, (label, example) in zip(sample_columns, EXAMPLES.items()):
            column.button(label, on_click=load_example, args=(example,), width="stretch")

        with st.form("analyze"):
            ticket = st.text_area(
                "Customer message", key="ticket", height=135, max_chars=2000,
                placeholder="Paste a sample customer message here…",
            ).strip()
            mode = st.radio("Drafting mode", ["Demo", "OpenAI API"], horizontal=True)
            submitted = st.form_submit_button("Analyze ticket", type="primary")

    if submitted:
        st.session_state.pop("last_result", None)
        st.session_state.pop("draft_editor", None)
        api_key = os.getenv("OPENAI_API_KEY", "").strip() if mode == "OpenAI API" else ""
        if not ticket:
            st.warning("Enter a customer message first.")
        elif mode == "OpenAI API" and not api_key:
            st.warning("Set OPENAI_API_KEY in your terminal and restart Streamlit to use this mode.")
        else:
            model = os.getenv("OPENAI_MODEL", "").strip() or DEFAULT_MODEL
            with st.spinner("Analyzing ticket…"):
                result = analyze_ticket(ticket, articles, api_key=api_key, model=model)
            st.session_state.last_result = (mode, result)
            if result.status == "review":
                try:
                    enqueue(ticket, result.message)
                except sqlite3.Error:
                    st.session_state.pop("last_result")
                    st.error("The review queue could not save this ticket. Try again.")

    if "last_result" not in st.session_state:
        return

    result_mode, result = st.session_state.last_result
    if result.status == "draft":
        with st.container(border=True):
            st.subheader("Draft reply")
            if result_mode == "Demo":
                st.caption("Demo draft assembled from the best-matching FAQ article.")
            st.text_area("Edit reply", value=result.message, key="draft_editor", height=150)
            st.markdown("**FAQ sources**")
            for article in result.sources:
                st.markdown(f"- [{article.title}](?faq={article.id})")
    elif result.status == "review":
        st.warning(f"Added to the review queue. {result.message}")
    else:
        st.error(result.message)
        if result.details:
            st.text(result.details)


def show_review_queue():
    st.subheader("Review queue")
    try:
        tickets = open_tickets()
        if not tickets:
            st.info("There are no tickets awaiting review.")
        for item in tickets:
            with st.container(border=True):
                st.caption(f"Ticket #{item['id']} · {item['reason']}")
                st.text(item["ticket"])
                if st.button("Mark reviewed", key=f"review-{item['id']}"):
                    mark_reviewed(item["id"])
                    st.rerun()
    except sqlite3.Error:
        st.error("The review queue could not be loaded or updated. Try again.")


st.set_page_config(page_title="Papertrail Help Desk", layout="centered")
st.title("Papertrail Help Desk")
articles = load_faq()

if "faq" in st.query_params:
    st.markdown("[← Help desk](./)")
    article = next((item for item in articles if item.id == st.query_params["faq"]), None)
    if article is None:
        st.warning("That FAQ article could not be found.")
    else:
        st.header(article.title)
        st.write(article.answer)
else:
    st.caption("Draft support replies from the FAQ for a fictional stationery shop.")
    workspace, review, faq = st.tabs(["Compose", "Review queue", "Knowledge base"])
    with workspace:
        show_workspace(articles)
    with review:
        show_review_queue()
    with faq:
        for article in articles:
            with st.expander(article.title):
                st.write(article.answer)
