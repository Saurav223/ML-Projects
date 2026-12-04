import streamlit as st
import preprocessor
import helper
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Page Configuration & Elegant UI Styling
st.set_page_config(
    page_title="WhatsApp Chat Analyzer",
    page_icon="💬",
    layout="wide"
)

st.markdown("""
    <style>
    div[data-testid="metric-container"] {
        background-color: #1E293B;
        border: 1px solid #334155;
        padding: 18px 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
    }
    </style>
""", unsafe_allow_html=True)

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

# 2. Sidebar Setup
st.sidebar.title("💬 WhatsApp Chat Analyzer")
st.sidebar.markdown("Upload your exported `.txt` chat file to explore message trends, activity patterns, and word insights.")

uploaded_file = st.sidebar.file_uploader("Choose a chat file (.txt)", type=["txt"])

if uploaded_file is not None:
    bytes_data = uploaded_file.getvalue()
    data = bytes_data.decode('utf-8')
    df = preprocessor.preprocess(data)

    # Safely build user dropdown list
    user_list = df['user'].unique().tolist()
    if 'group_notification' in user_list:
        user_list.remove('group_notification')
    user_list.sort()
    user_list.insert(0, 'Overall')

    selected_user = st.sidebar.selectbox('👤 Show analysis for', user_list)

    if st.sidebar.button('🚀 Run Analysis', use_container_width=True):
        st.title(f"📊 Chat Analysis: {selected_user}")

        with st.expander("📄 Preview Processed Chat Data"):
            st.dataframe(df, use_container_width=True)

        # --- SECTION 1: TOP KPI METRICS ---
        num_messages, words, num_media, num_url = helper.fetch_stats(selected_user, df)
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("💬 Total Messages", f"{num_messages:,}")
        col2.metric("📝 Total Words", f"{words:,}")
        col3.metric("🖼️ Media Shared", f"{num_media:,}")
        col4.metric("🔗 Links Shared", f"{num_url:,}")

        st.divider()

        # --- SECTION 2: TIMELINES ---
        st.subheader("📈 Message Timelines")
        t_col1, t_col2 = st.columns(2)

        with t_col1:
            st.markdown("**Monthly Timeline**")
            timeline = helper.monthly_timeline(selected_user, df)
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.plot(timeline['time'], timeline['message'], color='#10B981', marker='o', linewidth=2)
            plt.xticks(rotation=45, ha='right')
            ax.set_ylabel("Messages")
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            plt.tight_layout()
            st.pyplot(fig)

        with t_col2:
            st.markdown("**Daily Timeline**")
            daily_timeline = helper.daily_timeline(selected_user, df)
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.plot(daily_timeline['only_date'], daily_timeline['message'], color='#6366F1', linewidth=1.5)
            plt.xticks(rotation=45, ha='right')
            ax.set_ylabel("Messages")
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            plt.tight_layout()
            st.pyplot(fig)

        st.divider()

        # --- SECTION 3: ACTIVITY MAPS ---
        st.subheader("🗓️ Activity Patterns")
        a_col1, a_col2 = st.columns(2)

        with a_col1:
            st.markdown("**Busiest Days**")
            busy_day = helper.week_activity_map(selected_user, df)
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.bar(busy_day.index, busy_day.values, color='#F59E0B', edgecolor='none')
            plt.xticks(rotation=45, ha='right')
            ax.set_ylabel("Messages")
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            plt.tight_layout()
            st.pyplot(fig)

        with a_col2:
            st.markdown("**Busiest Months**")
            busy_month = helper.month_activity_map(selected_user, df)
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.bar(busy_month.index, busy_month.values, color='#EC4899', edgecolor='none')
            plt.xticks(rotation=45, ha='right')
            ax.set_ylabel("Messages")
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            plt.tight_layout()
            st.pyplot(fig)

        st.markdown("**Weekly Activity Heatmap (Day vs. Hour)**")
        user_heatmap = helper.activity_heatmap(selected_user, df)
        if not user_heatmap.empty:
            fig, ax = plt.subplots(figsize=(14, 5))
            sns.heatmap(user_heatmap, cmap="YlGnBu", linewidths=0.5, ax=ax)
            ax.set_xlabel("Time Period (24-Hour)")
            ax.set_ylabel("Day of Week")
            plt.tight_layout()
            st.pyplot(fig)

        st.divider()

        # --- SECTION 4: MOST BUSY USERS (OVERALL ONLY) ---
        if selected_user == 'Overall':
            st.subheader("🏆 Most Active Users")
            x, new_df = helper.most_busy_users(df)
            u_col1, u_col2 = st.columns([3, 2])

            with u_col1:
                fig, ax = plt.subplots(figsize=(8, 4.5))
                ax.bar(x.index, x.values, color='#3B82F6')
                plt.xticks(rotation=30, ha='right')
                ax.set_ylabel("Messages Sent")
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                plt.tight_layout()
                st.pyplot(fig)

            with u_col2:
                st.dataframe(new_df, use_container_width=True, hide_index=True)

            st.divider()

        # --- SECTION 5: WORDCLOUD & MOST COMMON WORDS ---
        st.subheader("🔤 Vocabulary & Word Insights")
        w_col1, w_col2 = st.columns(2)

        with w_col1:
            st.markdown("**Word Cloud**")
            df_wc = helper.create_wordcloud(selected_user, df)
            fig, ax = plt.subplots(figsize=(8, 5))
            ax.imshow(df_wc, interpolation='bilinear')
            ax.axis("off")
            plt.tight_layout()
            st.pyplot(fig)

        with w_col2:
            st.markdown("**Top 20 Most Common Words**")
            most_common_df = helper.most_common_words(selected_user, df)
            if not most_common_df.empty:
                fig, ax = plt.subplots(figsize=(8, 5))
                ax.barh(most_common_df['Word'][::-1], most_common_df['Count'][::-1], color='#8B5CF6')
                ax.set_xlabel("Frequency")
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                plt.tight_layout()
                st.pyplot(fig)
            else:
                st.info("No text words found to analyze.")

        st.divider()

        # --- SECTION 6: EMOJI ANALYSIS ---
        st.subheader("😀 Emoji Analysis")
        emoji_df = helper.emoji_helper(selected_user, df)

        if not emoji_df.empty:
            e_col1, e_col2 = st.columns([2, 3])
            with e_col1:
                st.dataframe(emoji_df, use_container_width=True, hide_index=True)
            with e_col2:
                fig, ax = plt.subplots(figsize=(6, 6))
                ax.pie(
                    emoji_df['Count'].head(5),
                    labels=emoji_df['Emoji'].head(5),
                    autopct="%0.1f%%",
                    startangle=140,
                    colors=['#3B82F6', '#10B981', '#F59E0B', '#EC4899', '#8B5CF6']
                )
                ax.set_title("Top 5 Emojis Share")
                st.pyplot(fig)
        else:
            st.info("No emojis found in the selected messages.")
else:
    st.info("👈 Upload a WhatsApp `.txt` export file from the sidebar and click **Run Analysis** to get started.")