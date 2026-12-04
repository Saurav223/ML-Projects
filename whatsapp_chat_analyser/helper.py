from urlextract import URLExtract
from wordcloud import WordCloud
import pandas as pd
from collections import Counter
import emoji
import os

extract = URLExtract()

def _clean_messages(df):
    """Helper to remove group notifications, media placeholders, and empty messages."""
    temp = df[df['user'] != 'group_notification']
    temp = temp[~temp['message'].str.contains(r'<.*(?:omitted|message)>', regex=True, na=False)]
    temp = temp[temp['message'].str.strip() != '']
    return temp

def fetch_stats(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    num_messages = df.shape[0]

    # Count words excluding media placeholders like <image omitted>
    clean_df = _clean_messages(df)
    words = []
    for message in clean_df['message']:
        words.extend(message.split())

    num_media = df[df['message'].str.contains(r'<.*(?:omitted|message)>', regex=True, na=False)].shape[0]

    url = []
    for message in df['message']:
        url.extend(extract.find_urls(message))

    return num_messages, len(words), num_media, len(url)

def most_busy_users(df):
    temp = df[df['user'] != 'group_notification']
    x = temp['user'].value_counts().head()
    percent_df = round((temp['user'].value_counts() / temp.shape[0]) * 100, 2).reset_index()
    percent_df.columns = ['User', 'Percentage (%)']
    return x, percent_df

def create_wordcloud(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = _clean_messages(df)
    text = temp['message'].str.cat(sep=" ")
    if not text.strip():
        text = "No_Words"

    wc = WordCloud(
        width=800,
        height=400,
        min_font_size=10,
        background_color='white',
        colormap='viridis'
    )
    df_wc = wc.generate(text)
    return df_wc

def most_common_words(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = _clean_messages(df)

    # Load stop_hinglish.txt if present in the folder, otherwise use built-in stop words
    stop_words = {
        'the', 'is', 'in', 'to', 'and', 'a', 'of', 'for', 'on', 'it', 'with',
        'as', 'was', 'at', 'by', 'an', 'be', 'this', 'that', 'are', 'from',
        'or', 'have', 'has', 'had', 'not', 'but', 'what', 'all', 'were', 'when',
        'we', 'there', 'can', 'you', 'your', 'me', 'my', 'i', 'so', 'if', 'no'
    }
    if os.path.exists('stop_hinglish.txt'):
        with open('stop_hinglish.txt', 'r', encoding='utf-8') as f:
            stop_words.update(f.read().split())

    words = []
    for message in temp['message']:
        for word in message.lower().split():
            if word not in stop_words and len(word) > 1:
                words.append(word)

    most_common_df = pd.DataFrame(Counter(words).most_common(20), columns=['Word', 'Count'])
    return most_common_df

def emoji_helper(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    emojis = []
    for message in df['message']:
        # Compatible with modern emoji>=2.0.0 as well as older versions
        if hasattr(emoji, 'EMOJI_DATA'):
            emojis.extend([c for c in message if c in emoji.EMOJI_DATA])
        else:
            emojis.extend([c for c in message if c in emoji.UNICODE_EMOJI['en']])

    emoji_df = pd.DataFrame(Counter(emojis).most_common(len(Counter(emojis))), columns=['Emoji', 'Count'])
    return emoji_df

def monthly_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()
    timeline['time'] = timeline['month'] + "-" + timeline['year'].astype(str)
    return timeline

def daily_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    daily_timeline_df = df.groupby('only_date').count()['message'].reset_index()
    return daily_timeline_df

def week_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['day_name'].value_counts()

def month_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['month'].value_counts()

def activity_heatmap(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    user_heatmap = df.pivot_table(
        index='day_name',
        columns='period',
        values='message',
        aggfunc='count'
    ).fillna(0)
    return user_heatmap