from django.test import TestCase

import random
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# Dữ liệu huấn luyện 
training_data = [
    ("chào bạn", "Chào bạn! Tôi có thể giúp gì?"),
    ("sách sạn tên gì", "Khách sạn của chúng tôi tên UPT Hotel, hân hạnh được phục vụ quý khách"),
    ("hi", "Chào bạn! Tôi có thể giúp gì?"),
    ("hello", "Chào bạn! Tôi có thể giúp gì?"),
    ("bạn tên là gì", "Tôi là chatbot nhóm 10 ."),
    ("Chúng tôi làm việc từ 8:00 đến 17:00, T2 đến T7."),
    ("chổ bạn còn phòng trống không", "bạn hãy liện hệ : 0337151201 để được hỗ trợ"),
    ("giá phòng bao nhiêu", "Chào bạn! giá phòng của chúng tôi giao động từ 500.000 đến 1.000.000"),
    ("tạm biệt", "Hẹn gặp lại!"),
    ("cảm ơn", "Không có gì!"),
    ("giờ là mấy giờ", "Xin lỗi, tôi chưa biết xem giờ."),
]

# Tách dữ liệu
X_train = [x[0] for x in training_data]
y_train = [x[1] for x in training_data]

# Vector hóa dữ liệu
vectorizer = TfidfVectorizer()
X_vec = vectorizer.fit_transform(X_train)

# Huấn luyện mô hình phân loại
model = LogisticRegression()
model.fit(X_vec, y_train)

# Hàm chat
def chatbot_response(user_input):
    user_vec = vectorizer.transform([user_input])
    response = model.predict(user_vec)[0]
    return response

# Vòng lặp chat
print("Bot: Xin chào! Hãy trò chuyện với tôi (gõ 'exit' để thoát).")
while True:
    user_input = input("You: ")
    if user_input.lower() == "exit":
        print("Bot: Tạm biệt nhé!")
        break
    print("Bot:", chatbot_response(user_input))
