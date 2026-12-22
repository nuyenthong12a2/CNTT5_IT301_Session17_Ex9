"""Bảng xếp hạng shop theo điểm đánh giá trên Lazada."""


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def is_valid_code(code):
    """Có sẵn. Mã shop hợp lệ: SL và đúng 3 chữ số, ví dụ SL101."""
    return len(code) == 5 and code[:2] == "SL" and code[2:].isdigit()


def is_valid_rating(rating):
    """Điểm hợp lệ nằm trong đoạn [0, 5]."""
    return 0 <= rating <= 5


def comes_before(first, second):
    """True nếu cặp first (mã, điểm) phải đứng trước cặp second."""
    first_code, first_rating = first
    second_code, second_rating = second
    if first_rating != second_rating:
        return first_rating > second_rating
    return first_code < second_code


class SellerRanking:
    def __init__(self):
        # board: list các cặp (mã, điểm), luôn ở trạng thái đã xếp.
        self.board = []
        # rating_by_code: tra "shop đã có" và điểm hiện tại trong O(1) trung bình.
        self.rating_by_code = {}

    def add(self, code, rating):
        """Thêm shop mới với điểm rating (0 đến 5); trả về thông báo."""
        code = normalize(code)
        if not is_valid_code(code):
            return f"Mã không hợp lệ: {code}"
        if not is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        if code in self.rating_by_code:
            return f"Shop đã có: {code}"
        self._place(code, rating)
        return f"Đã thêm {code}: {rating} sao"

    def update(self, code, rating):
        """Đổi điểm của shop đã có, giữ bảng đúng thứ tự; trả về thông báo."""
        code = normalize(code)
        if not is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        if code not in self.rating_by_code:
            return f"Không có shop {code}"
        old_rating = self.rating_by_code[code]
        # Bỏ dòng cũ trước khi chèn lại để shop không xuất hiện hai lần. O(n).
        self.board.pop(self._find_position((code, old_rating)))
        self._place(code, rating)
        return f"Đã cập nhật {code}: {old_rating} -> {rating} sao"

    def top(self, k):
        """List k dòng đầu bảng dạng "1. SL103 4.9 sao"; k <= 0 trả về []."""
        if k <= 0:
            return []
        # Chỉ duyệt min(k, n) dòng đầu.
        return [f"{rank}. {code} {rating} sao"
                for rank, (code, rating) in enumerate(self.board[:k], start=1)]

    def rank_of(self, code):
        """Thông báo hạng của shop dạng "SL103 đứng thứ 2/4"."""
        code = normalize(code)
        if code not in self.rating_by_code:
            return f"Không có shop {code}"
        position = self._find_position((code, self.rating_by_code[code]))
        return f"{code} đứng thứ {position + 1}/{len(self.board)}"

    def _find_position(self, entry):
        """Tìm nhị phân vị trí của entry đang có trong bảng. O(log n)."""
        low, high = 0, len(self.board) - 1
        while low < high:
            middle = (low + high) // 2
            if comes_before(self.board[middle], entry):
                low = middle + 1
            else:
                high = middle
        return low

    def _place(self, code, rating):
        """Một lượt Insertion sort: dời các dòng đứng sau xuống một ô. O(n)."""
        entry = (code, rating)
        self.board.append(entry)
        index = len(self.board) - 1
        while index > 0 and comes_before(entry, self.board[index - 1]):
            self.board[index] = self.board[index - 1]
            index -= 1
        self.board[index] = entry
        self.rating_by_code[code] = rating


if __name__ == "__main__":
    ranking = SellerRanking()
    for code, rating in (("SL101", 4.6), ("SL102", 4.9), (" sl103 ", 4.6), ("SL1A4", 4.0),
                         ("SL104", 5.3), ("SL101", 3.0), ("SL105", 3.8)):
        print(ranking.add(code, rating))
    print("\n".join(ranking.top(3)))
    print(ranking.update("SL105", 4.95))
    print(ranking.update("SL999", 4.0))
    print(ranking.rank_of("sl103"), "|", ranking.rank_of("SL105"))
    print(ranking.top(0), len(ranking.top(10)))