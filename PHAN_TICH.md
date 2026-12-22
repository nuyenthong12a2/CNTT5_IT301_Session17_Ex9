# Phân tích và thiết kế: bảng xếp hạng shop

## 1. Input / Output

Mã luôn được chuẩn hóa bằng `normalize` trước khi kiểm tra hay tra cứu.

| Phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add` | `code: str`, `rating: float/int` | `str`: `Đã thêm SL101: 4.6 sao` | Bẫy 1: `Mã không hợp lệ: SL1A4`, hoặc `Shop đã có: SL101` (kể cả khi nhập `" sl101 "`). Bẫy 3: `Điểm không hợp lệ: 5.3`. Kiểm tra theo thứ tự mã, điểm, trùng. Bẫy 2: thêm bình thường, mã nhỏ đứng trước |
| `update` | `code: str`, `rating: float/int` | `str`: `Đã cập nhật SL105: 3.8 -> 4.95 sao` | Bẫy 3: `Điểm không hợp lệ: 7` (kiểm tra trước), sau đó `Không có shop SL999`. Bẫy 4: shop sang đúng hạng mới, số shop không đổi |
| `top` | `k: int` | `list[str]`: `["1. SL102 4.9 sao", ...]` | `k <= 0` hoặc bảng rỗng: `[]`. `k` lớn hơn số shop: cả bảng |
| `rank_of` | `code: str` | `str`: `SL103 đứng thứ 2/4` | `Không có shop SL777` |

Bẫy 5 (dữ liệu lớn) không làm đổi giá trị trả về, chỉ yêu cầu đủ nhanh.

## 2. Thiết kế dữ liệu và hàm so sánh

Lưu hai cấu trúc:

- `board: list[(code, rating)]`: bảng luôn ở trạng thái đã xếp, dùng cho `top` và `rank_of`.
- `rating_by_code: dict[code -> rating]`: kiểm tra "shop đã có" và lấy điểm cũ trong O(1) trung bình.

**Bằng lời:** cặp `a` đứng trước cặp `b` nếu điểm của `a` cao hơn. Nếu bằng điểm thì `a` đứng trước khi mã của `a` nhỏ hơn (so sánh chuỗi).

```
HÀM comes_before(a, b):
    NẾU a.rating != b.rating:
        TRẢ VỀ a.rating > b.rating
    TRẢ VỀ a.code < b.code
```

## 3. Giải thuật update từng bước và lưu đồ

- **B1.** Chuẩn hóa mã.
- **B2.** Nếu điểm ngoài đoạn [0, 5]: báo `Điểm không hợp lệ`, dừng.
- **B3.** Nếu mã không có trong `rating_by_code`: báo `Không có shop`, dừng.
- **B4.** Lấy điểm cũ, tìm nhị phân vị trí dòng `(code, điểm cũ)` trong `board`.
- **B5.** Bỏ dòng đó khỏi `board`.
- **B6.** Thêm `(code, điểm mới)` vào cuối `board`.
- **B7.** Chừng nào dòng phía trên phải đứng sau dòng mới: dời dòng đó xuống một ô.
- **B8.** Đặt dòng mới vào ô trống, ghi điểm mới vào `rating_by_code`, trả thông báo.

```mermaid
flowchart TD
    A([update code, rating]) --> B[Chuẩn hóa mã]
    B --> C{0 <= rating <= 5?}
    C -- Không --> C1([Điểm không hợp lệ])
    C -- Có --> D{Shop đã có?}
    D -- Không --> D1([Không có shop])
    D -- Có --> E[Tìm vị trí dòng cũ và bỏ khỏi bảng]
    E --> F[Thêm dòng mới vào cuối, i = vị trí cuối]
    F --> G{i > 0 và dòng mới đứng trước board i-1?}
    G -- Có --> H[board i = board i-1, i = i - 1]
    H --> G
    G -- Không --> I[board i = dòng mới, cập nhật dict]
    I --> J([Đã cập nhật])
```

**Vì sao phải bỏ shop khỏi bảng trước khi chèn lại?**

- Nếu không bỏ, bảng có hai dòng của cùng một shop: shop bị hiện hai lần, số shop tăng lên, các shop đứng sau bị tụt hạng oan.
- Phải tìm dòng cũ bằng **điểm cũ**, nên cần làm việc này trước khi ghi đè điểm trong dict.
- Bước chèn giả định bảng đang xếp đúng. Một dòng mang điểm cũ không còn đúng sẽ phá giả định đó.

## 4. Chạy tay bảy lệnh add

Bảng ghi theo dạng `mã(điểm)`, từ hạng 1 trở xuống.

| Lệnh | Thông báo | Bảng sau lệnh |
|---|---|---|
| `add("SL101", 4.6)` | Đã thêm SL101: 4.6 sao | SL101(4.6) |
| `add("SL102", 4.9)` | Đã thêm SL102: 4.9 sao | SL102(4.9), SL101(4.6) |
| `add(" sl103 ", 4.6)` | Đã thêm SL103: 4.6 sao | SL102(4.9), SL101(4.6), SL103(4.6) |
| `add("SL1A4", 4.0)` | Mã không hợp lệ: SL1A4 | Không đổi |
| `add("SL104", 5.3)` | Điểm không hợp lệ: 5.3 | Không đổi |
| `add("SL101", 3.0)` | Shop đã có: SL101 | Không đổi |
| `add("SL105", 3.8)` | Đã thêm SL105: 3.8 sao | SL102(4.9), SL101(4.6), SL103(4.6), SL105(3.8) |

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Bẫy 1: đã có SL103, `add(" sl103 ", 4.0)` | `Shop đã có: SL103` | `Shop đã có: SL103` |
| Bẫy 1: `add` lần lượt `SL10`, `SL1A4`, `SL1001` | Cả ba báo mã không hợp lệ | `Mã không hợp lệ: SL10`, `... SL1A4`, `... SL1001` |
| Bẫy 2: thêm SL109, SL101, SL105 cùng 4.6 | SL101, SL105, SL109 | SL101, SL105, SL109 |
| Bẫy 3: có SL101(4.6), `add("SL104", -0.1)`, `update("SL101", 5.3)` | Hai lần báo điểm không hợp lệ, bảng chỉ có SL101(4.6) | `Điểm không hợp lệ: -0.1`, `Điểm không hợp lệ: 5.3`, `['1. SL101 4.6 sao']` |
| Bẫy 4: SL102(4.9), SL101(4.6), SL103(3.0); `update("SL103", 5.0)` | SL103, SL102, SL101 (3 shop) | SL103(5.0), SL102(4.9), SL101(4.6) |
| Bẫy 4: tiếp theo `update("SL103", 0)` | SL102, SL101, SL103 (3 shop) | SL102(4.9), SL101(4.6), SL103(0) |
| Bẫy 5: 1.000 shop, 2.000 lần cập nhật | Dưới 3 giây, đúng thứ tự, 1.000 shop | Khoảng 0,18 giây, đúng thứ tự, 1.000 shop |

Kịch bản `python xep_hang_shop.py` in đúng đề; `pytest -q`: 6 passed.

## 6. Độ phức tạp

n là số shop. Coi một lần so sánh hai mã là O(1) vì mã dài cố định.

| Phương thức | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `add` | O(n): dời tối đa n dòng; tra dict O(1) trung bình | O(1) (khấu hao) |
| `update` | O(n): tìm nhị phân O(log n), bỏ dòng O(n), chèn O(n) | O(1) |
| `top` | O(min(k, n)) | O(min(k, n)) cho list trả về |
| `rank_of` | O(log n): tìm nhị phân | O(1) |

Toàn bộ cấu trúc dữ liệu chiếm O(n).

**So với xếp lại cả bảng bằng Insertion sort sau mỗi lần cập nhật:**

- Nếu bảng đang gần như đã xếp và chỉ một shop đổi điểm (sửa tại chỗ rồi chạy Insertion sort), chi phí cũng là O(n), nhưng luôn phải duyệt và so sánh qua cả bảng.
- Nếu dựng lại từ dữ liệu chưa xếp (ví dụ từ dict), trung bình và xấu nhất là O(n²). Với n = 1.000 là khoảng 250.000 phép so sánh trung bình mỗi lần, so với tối đa khoảng 1.000 lần dời khi chỉ chèn một shop.
- Cách đã chọn chỉ đụng tới những dòng nằm sau vị trí cũ và vị trí mới của shop.