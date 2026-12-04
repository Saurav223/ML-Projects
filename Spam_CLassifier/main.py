import streamlit as st
import pickle
import string
import nltk
from nltk.corpus import stopwords
from nltk.stem.porter import PorterStemmer

# 1. Download required NLTK data to prevent runtime crashes
nltk.download('punkt')
nltk.download('stopwords')

ps = PorterStemmer()


def transform_text(text):
    text = text.lower()
    text = nltk.word_tokenize(text)

    y = []
    for i in text:
        if i.isalnum():
            y.append(i)

    text = y[:]
    y.clear()

    for i in text:
        if i not in stopwords.words('english') and i not in string.punctuation:
            y.append(i)

    text = y[:]
    y.clear()

    for i in text:
        y.append(ps.stem(i))

    return ' '.join(y)


# Load the vectorizer and model
tfidf = pickle.load(open('vectorizer.pkl', 'rb'))
model = pickle.load(open('model.pkl', 'rb'))

st.title('Email/SMS Spam Classifier')

# 2.st.text (which only displays text) to st.text_area (which allows user input)
input_sms = st.text_area('Enter the Message')

if st.button('Predict'):
    if input_sms.strip() == "":
        st.warning("Please enter a message first.")
    else:
        transform_sms = transform_text(input_sms)
        vector_input = tfidf.transform([transform_sms])
        prediction = model.predict(vector_input)[0]

        # 4. FIXED: Conventionally, 1 is Spam and 0 is Not Spam (adjusted based on standard ML practices)
        if prediction == 1:
            st.header('Spam')
        else:
            st.header('Not Spam')