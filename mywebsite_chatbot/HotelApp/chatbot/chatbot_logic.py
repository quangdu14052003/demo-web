import random
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import os
import joblib 
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.feature_selection import SelectKBest, chi2


MODEL_PATH = 'chatbot_model.pkl'
VECTORIZER_PATH = 'tfidf_vectorizer.pkl'

# Dữ liệu huấn luyện
training_data = [
    ("chào", "Chào bạn! Tôi có thể giúp gì cho bạn về khách sạn UPT?"),
    ("hello", "Xin chào! Bạn cần thông tin gì về khách sạn chúng tôi?"),
    ("hi", "Chào bạn! Tôi là trợ lý ảo của UPT Hotel."),
    # Giảm bớt các câu trả lời trùng lặp
    ("khách sạn tên gì", "Khách sạn của chúng tôi tên UPT Hotel ★★★★★"),
    ("tên khách sạn", "UPT Hotel - Khách sạn 5 sao tại Phan Thiết"),
    ("bạn tên là gì", "Tôi là chatbot UPT, trợ lý ảo của khách sạn UPT"),
    # Thêm nhiều biến thể câu hỏi
    ("có phòng không", "Hiện chúng tôi còn phòng. Bạn muốn đặt loại phòng nào?"),
    ("còn phòng trống không", "Vui lòng cho biết ngày nhận phòng để tôi kiểm tra ạ"),
    ("đặt phòng", "Bạn có thể đặt phòng qua website hoặc gọi 0337151201"),
    ("giá phòng", "Giá phòng từ 500k-1tr VNĐ. Bạn muốn biết giá cụ thể loại phòng nào?"),
    ("giá cả thế nào", "Giá phòng thay đổi theo mùa. Hiện từ 500k-1tr VNĐ/đêm"),
    ("dịch vụ gì", "Chúng tôi có: hồ bơi, spa, nhà hàng, gym. Bạn quan tâm dịch vụ nào?"),
    # Thêm các từ khóa đặc trưng
    ("upt hotel", "UPT Hotel - Khách sạn 5 sao tại Phan Thiết, hotline: 0337151201"),
    ("địa chỉ", "Số 123, đường ABC, Phan Thiết. Xem bản đồ tại website chúng tôi"),
]

# Tách dữ liệu
X_train = [x[0] for x in training_data]
y_train = [x[1] for x in training_data]

vectorizer = None
model = None

def train_and_save_chatbot():
    """
    Huấn luyện mô hình chatbot và lưu lại.
    Chỉ nên chạy một lần hoặc khi dữ liệu huấn luyện thay đổi.
    """
    global vectorizer, model
    print("Đang huấn luyện và lưu mô hình chatbot...")
    vectorizer = TfidfVectorizer()
    X_vec = vectorizer.fit_transform(X_train)

    model = LogisticRegression(max_iter=2000) # Tăng max_iter nếu gặp cảnh báo hội tụ
    model.fit(X_vec, y_train)


    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) # Đường dẫn tới thư mục HotelApp
    model_path_abs = os.path.join(base_dir, MODEL_PATH)
    vectorizer_path_abs = os.path.join(base_dir, VECTORIZER_PATH)

    joblib.dump(model, model_path_abs)
    joblib.dump(vectorizer, vectorizer_path_abs)
    print("Huấn luyện và lưu mô hình hoàn tất.")
    print(f"Mô hình được lưu tại: {model_path_abs}")
    print(f"Vectorizer được lưu tại: {vectorizer_path_abs}")


def load_chatbot_resources():

    global vectorizer, model
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    model_path_abs = os.path.join(base_dir, MODEL_PATH)
    vectorizer_path_abs = os.path.join(base_dir, VECTORIZER_PATH)

    if os.path.exists(model_path_abs) and os.path.exists(vectorizer_path_abs):
        print("Đang tải mô hình chatbot đã lưu...")
        model = joblib.load(model_path_abs)
        vectorizer = joblib.load(vectorizer_path_abs)
        print("Tải mô hình hoàn tất.")
    else:
        print(f"Không tìm thấy mô hình đã lưu tại: {model_path_abs} và {vectorizer_path_abs}. Đang huấn luyện lại...")
        train_and_save_chatbot()

# Tải hoặc huấn luyện mô hình khi file này được import
load_chatbot_resources()

# Hàm chat
def get_chatbot_response(user_input):
    if vectorizer is None or model is None:
        return "Chatbot đang bảo trì. Vui lòng thử lại sau."
    
    # Xử lý input
    user_input = user_input.lower().strip()
    
    # Kiểm tra các từ khóa quan trọng trước
    keyword_responses = {
        'phòng': "Bạn muốn thông tin về phòng đơn, đôi hay suite?",
        'giá': "Giá phòng từ 500k-1tr VNĐ. Bạn cần biết giá ngày cụ thể nào?",
        'đặt': "Bạn có thể đặt phòng online hoặc gọi 0337151201",
        'địa chỉ': "Khách sạn ở số 123, đường ABC, Phan Thiết",
        'dịch vụ': "Chúng tôi có: hồ bơi, spa, nhà hàng, gym"
    }
    
    for kw, response in keyword_responses.items():
        if kw in user_input:
            return response
    
    # Dùng model nếu không khớp từ khóa
    try:
        user_vec = vectorizer.transform([user_input])
        response = model.predict(user_vec)[0]
        return response
    except:
        return "Xin lỗi, tôi chưa hiểu. Bạn có thể hỏi về phòng, giá, đặt phòng hoặc dịch vụ."

def train_and_save_chatbot():
    global vectorizer, model
    print("Đang huấn luyện và lưu mô hình chatbot...")
    
    # Cải thiện vectorizer với stop words và n-gram
    vectorizer = TfidfVectorizer(
        stop_words=['ạ', 'vui lòng', 'cho tôi', 'có'], 
        ngram_range=(1, 2),
        min_df=2
    )
    
    # Tạo pipeline với feature selection
    model = make_pipeline(
        vectorizer,
        SelectKBest(chi2, k=10),
        LogisticRegression(max_iter=2000, class_weight='balanced')
    )