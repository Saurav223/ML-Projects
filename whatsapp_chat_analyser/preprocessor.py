import pandas as pd
import re


def preprocess(data):
    # Clean hidden Unicode characters common in WhatsApp exports
    data = data.replace('\u202f', ' ').replace('\u200e', '')

    pattern = r'\[\d{1,2}/\d{1,2}/\d{2,4},\s+\d{1,2}:\d{2}:\d{2}\s+(?:AM|PM|am|pm)\]\s*'

    messages_raw = re.split(pattern, data)[1:]
    dates = re.findall(pattern, data)

    df = pd.DataFrame({'user_message': messages_raw, 'message_date': dates})

    # Strip brackets and whitespace from dates to parse them correctly
    cleaned_dates = df['message_date'].str.strip('[] ')
    df['date'] = pd.to_datetime(cleaned_dates, format='%m/%d/%y, %I:%M:%S %p', errors='coerce')
    df.drop(columns=['message_date'], inplace=True)

    users = []
    messages = []
    for msg in df['user_message']:
        first_line = msg.split('\n', 1)[0]
        if ':' in first_line:
            user, message = msg.split(':', 1)
            users.append(user.strip())
            messages.append(message.strip())
        else:
            users.append('group_notification')
            messages.append(msg.strip())

    df['user'] = users
    df['message'] = messages
    df.drop(columns=['user_message'], inplace=True)

    # Date and time features for timelines and heatmaps
    df['only_date'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['day_name'] = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute

    # Create 1-hour time periods for the activity heatmap (e.g., 23-00, 00-1, 14-15)
    period = []
    for hour in df['hour']:
        if hour == 23:
            period.append(f"{hour}-00")
        elif hour == 0:
            period.append(f"00-{hour + 1}")
        else:
            period.append(f"{hour}-{hour + 1}")
    df['period'] = period

    return df