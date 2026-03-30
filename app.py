import os
import json
import streamlit as st
from dotenv import load_dotenv
from pipeline import multi_agent_pipeline

load_dotenv()

# UI Setup
st.set_page_config(page_title="Support Intelligence", layout="wide", page_icon="🛡️")
st.title("🛡️ Policy-Grounded Support Assistant")
st.info("System utilizing 4-Agent Architecture: Triage, Retrieval, Resolution, and Compliance.")

# Sidebar for Order Context
with st.sidebar:
    st.header("📦 Order Metadata")
    order_context_raw = st.text_area(
        "Order JSON",
        value=json.dumps({
            "order_date": "2024-03-01",
            "item_category": "apparel",
            "fulfillment_type": "first-party",
            "shipping_region": "EU",
            "order_status": "delivered"
        }, indent=2),
        height=250
    )

# Main Ticket Input
st.subheader("📩 Incoming Support Ticket")
ticket = st.text_area("Customer Message", placeholder="e.g., I want to return my used swimsuit...", height=150)

if st.button("Analyze & Resolve"):
    if not ticket:
        st.warning("Please enter a ticket message.")
    else:
        try:
            order_context = json.loads(order_context_raw)
            with st.spinner("Agents are collaborating on a resolution..."):
                result = multi_agent_pipeline(ticket, order_context)
            
            # Defensive check to ensure result isn't empty
            if not result:
                st.error("The pipeline returned no result. Please check your API keys and logs.")
                st.stop()

            # Layout for results
            col1, col2 = st.columns(2)
            
            # Safely extract classification info
            classification_data = result.get("classification") or {}
            
            with col1:
                st.success("### ⚖️ Agent Decision")
                decision = result.get("decision", "Unknown")
                st.metric("Final Action", decision.upper())
                st.write(f"**Rationale:** {result.get('rationale', 'No rationale provided.')}")
                
                clarifying = result.get('clarifying_questions', [])
                if clarifying:
                    st.warning("#### ❓ Missing Information")
                    for q in clarifying:
                        st.write(f"- {q}")

            with col2:
                st.info("### 📊 Classification")
                # Using .get() with fallbacks to avoid 'None' display
                issue_type = classification_data.get('issue_type', 'Not Classified')
                confidence = classification_data.get('confidence', 'N/A')
                
                st.write(f"**Issue Type:** {issue_type}")
                st.write(f"**Confidence:** {confidence}")
                
                st.subheader("📚 Verified Citations")
                citations = result.get("citations", [])
                if citations:
                    for c in citations:
                        st.markdown(f"- `{c}`")
                else:
                    st.error("No citations found.")

            st.divider()
            
            st.subheader("💬 Customer-Ready Response")
            st.chat_message("assistant").write(result.get("customer_response", "No response generated."))
            
            st.subheader("🛠️ Internal Next Steps")
            st.code(result.get("next_steps", "Manual review required."), language="text")

        except json.JSONDecodeError:
            st.error("Invalid Order Context JSON format.")
        except Exception as e:
            st.error(f"System Error: {str(e)}")