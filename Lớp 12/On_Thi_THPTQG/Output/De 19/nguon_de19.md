# Hồ sơ nguồn và ma trận Đề 19

Đề ôn Toán hướng tới THPTQG 2027, mã đề 0019, thời gian 90 phút. Chế độ chế mới hoàn toàn, nhắm phân loại 9+ (soạn ngày 11/12/2026).
Ngữ liệu RAG tại [sample_de_19.md](../../../Nguon_Tai_Lieu/_index/sample_de_19.md).
Số trang tính từ trang đầu PDF, kể cả bìa.

## Bốn câu thuộc quota nguồn

| Câu | Tài liệu | Trang PDF, bài gốc | Chế tác và nút thắt |
|---|---|---|---|
| II.2 | Vận dụng cao.pdf | 153, Câu 438 | Đổi sơ đồ cửa, thêm ý số lượt đi và xác suất có điều kiện "chưa từng vào Phòng 4". Phải lập hệ trạng thái, rồi coi Phòng 4 là trạng thái dừng. |
| III.1 | Phương pháp tiếp cận bài toán thực tế trong đề thi THPT QG 2026 môn Toán.pdf | 7, Bài toán 3 | Đổi tọa độ, hướng và tốc độ bão. Ba bất phương trình bậc hai với bán kính tăng theo thời gian, rồi giao ba khoảng. |
| III.5 | Phương pháp trải phẳng giải một số bài toán ứng dụng thực tế – Đặng Việt Đông.pdf | 54, Câu 42 | Đổi kích thước để đoạn thẳng trên hình trải đi ra ngoài mặt nón cụt. Đường ngắn nhất là tiếp tuyến cộng cung mép trên (bẫy 39,7). |
| III.6 | Vận dụng cao.pdf | 171, Câu 490 | Đổi bảng 5×5 thành 5×7. Phân loại hai kiểu tô và trừ phần giao. |

## Ma trận Phần III

| Câu | Dạng | Nút thắt 9+ | Đáp số |
|---|---|---|---|
| III.1 | Vùng bão di chuyển, bán kính tăng | Giao ba khoảng nghiệm. | 18,6 |
| III.2 | Quả cầu trong bình parabol | Tự tìm điều kiện tiếp xúc rồi tích phân và trừ thể tích cầu. | 704 |
| III.3 | Cực trị trên mặt cầu | Dựng điểm Apollonius để đổi MA thành 2MA'. | 14,1 |
| III.4 | Hai phễu từ một đĩa tôn | Hàm đối xứng nhưng cực đại không ở điểm chia đôi (bẫy 97,9). | 98,6 |
| III.5 | Trải phẳng nón cụt | Đường thẳng không hợp lệ, phải đi men mép. | 41,7 |
| III.6 | Tô màu bảng 5×7 | Chứng minh cấu trúc theo hàng hoặc theo cột. | 936 |

## Mức độ dự kiến

- Phần I: câu 1–3, 8, 9 ở mức thông hiểu; câu 4–7, 10 vận dụng; câu 11, 12 vận dụng cao. Đáp án cân 3A-3B-3C-3D.
- Phần II: ý d của cả bốn câu là ý phân loại (chu vi nhỏ nhất, xác suất có điều kiện, cực tiểu trên miền bị chặn, khoảng cách phanh).

## Kiểm đáp án

Toàn bộ đáp án đã kiểm bằng SymPy, tính số, mô phỏng (II.2) và vét cạn (III.6).
Antigravity (`gemini-4-neon-high`) giải độc lập cả đề, không xem đáp án: khớp 22/22 câu.
Sáu hình TikZ do Antigravity (`gemini-4-neon-high`) vẽ trong một lượt, đã soát và chỉnh cỡ.
