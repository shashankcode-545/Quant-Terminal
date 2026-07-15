from __future__ import annotations

import streamlit as st

from services.data_pipeline import get_pipeline

_pipeline = get_pipeline()


@st.cache_data(ttl=600)
def get_options_chain(ticker):
    try:
        result = _pipeline.fetch_options(ticker)
        if not result.success:
            return None, None, []
        return result.data
    except Exception:
        return None, None, []


@st.cache_data(ttl=600)
def get_earnings_calendar(ticker=None):
    try:
        if ticker:
            result = _pipeline.fetch_earnings(ticker)
            if result.success:
                return result.data
        return None
    except Exception:
        return None
