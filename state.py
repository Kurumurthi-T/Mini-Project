def init_state(st):
    if "step" not in st.session_state:
        st.session_state.step = 1
        st.session_state.assets = []
        st.session_state.security = False
        st.session_state.beneficiary = ""
        st.session_state.inactivity_months = 0
