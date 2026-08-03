import urllib.request
import urllib.parse
from html.parser import HTMLParser
import re
from pathlib import Path

urls = [
    ("k3-course-registration", "https://qldt.hust.edu.vn/students", "student", "academic-affairs", "academic-policy", "Quy định Đăng ký Học phần và Đăng ký Lớp học ĐHBK Hà Nội"),
    ("k3-library-services", "https://library.hust.edu.vn/vi/node/483", "student", "library", "borrowing-policy", "Quy định Mượn trả và Gia hạn Tài liệu Thư viện Tạ Quang Bửu"),
    ("k3-dormitory-regulations", "https://ctt.hust.edu.vn/DisplayWeb/DisplayBaiViet?baiviet=35416", "student", "student-affairs", "accommodation", "Nội quy và Quy chế Quản lý Ký túc xá Bách khoa"),
    ("k3-faculty-grading-policy", "https://ctt.hust.edu.vn/Upload/Nguyen%20Quoc%20Dat/files/DTDH_QDQC/Hoctap/QCDT-2023-upload.pdf", "faculty", "academic-affairs", "grading-policy", "Quy chế Đào tạo Đại học về Chấm điểm và Xử lý Học vụ"),
    ("k3-general-campus-rules", "https://ctt.hust.edu.vn/DisplayWeb/DisplayBaiViet?baiviet=40325", "all", "administration", "campus-security", "Quy định An ninh Trật tự và Sử dụng Thẻ Cán bộ Sinh viên")
]

class HTMLTextCleaner(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = False

    def handle_starttag(self, tag, attrs):
        if tag in ["script", "style", "nav", "footer", "header"]:
            self.skip = True
        elif tag in ["p", "div", "h1", "h2", "h3", "li", "tr", "br"]:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ["script", "style", "nav", "footer", "header"]:
            self.skip = False
        elif tag in ["p", "div", "h1", "h2", "h3", "li", "tr"]:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)

    def get_text(self):
        text = "".join(self.parts)
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

for doc_id, url, audience, dept, cat, default_title in urls:
    print(f"Fetching {url}...")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            content_type = resp.headers.get_content_type()
            if "html" in content_type:
                html = resp.read().decode("utf-8", errors="ignore")
                cleaner = HTMLTextCleaner()
                cleaner.feed(html)
                extracted = cleaner.get_text()
                print(f"Extracted {len(extracted)} chars from {doc_id}")
            else:
                print(f"Non-HTML content type {content_type} for {doc_id}")
    except Exception as e:
        print(f"Failed to fetch {url}: {e}")
