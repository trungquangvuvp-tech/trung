# Loi ke tap 1 ban 6: hook cao trao, dem 20->16->7->3->0, la thu,
# Hom sau 20->3 "Con thuong me." 3->0, badge me 3 "Me thuong con." 3->0.
# (ten, boi canh, hanh dong, badge dau, toc do giong, loi ke)
SCENES = [
 ("hook", "dining_night", "silent", 0, 1.05,
  "Mít mở miệng... nhưng không một tiếng nào phát ra. Trên đầu cậu, con số đã về không. "
  "Mẹ vẫn ngồi chờ câu nói quan trọng nhất. Vì sao Mít không nói được nữa?"),
 ("luat_hen", "bedroom", "wave", 20, 1.10,
  "Ở thị trấn này, mỗi người chỉ được nói hai mươi từ mỗi ngày. Hết từ, miệng mở cũng chỉ có im lặng. "
  "Chữ viết không tính, nhưng Mít ghét viết nhất trần đời. Từ tối qua, mẹ ít nhìn Mít hơn, vì cậu đã cáu gắt với mẹ. "
  "Sáng nay, trước khi đi học, Mít dặn: “Tối nay chờ con!” Bốn từ. Còn mười sáu. "
  "Mít sẽ dùng chúng để nói điều gì với mẹ tối nay?"),
 ("duong", "street", "walk", 16, 1.12,
  "Trên đường đến trường, Mít mím chặt miệng như ngậm viên kẹo. Bơ chạy tới rủ chuyện, cậu chỉ vẫy tay. "
  "Bác bán xôi hỏi, cậu lắc đầu. Giữ từ giống giữ tiền tiêu vặt: không được tiêu hoang. "
  "Mười sáu từ vẫn còn nguyên."),
 ("lop", "classroom", "raise", 16, 1.15,
  "Nhưng tiết đầu, cô giáo bất ngờ gọi tên Mít. Cả lớp quay lại nhìn. "
  "Mít bật dậy đáp thật to: “Thưa cô, con nghĩ đáp án là số bảy.” Đúng đáp án, nhưng chỉ còn bảy từ. "
  "Giờ ra chơi, Bơ hỏi mượn cục tẩy. Mít định gật đầu, miệng lại nhanh hơn đầu: “Tẩy đây, cầm đi.” "
  "Bốn từ nữa bay mất. Chỉ còn ba, và ba từ ấy là dành cho mẹ."),
 ("banh", "stall", "jump", 3, 1.12,
  "Tan học, hàng bánh thơm phức. Người bán hỏi: ăn cay không cháu? Mít không dám mở miệng, chỉ gật đầu thật mạnh. "
  "Bánh cay xè, nước mắt chảy ròng ròng. Cậu muốn hét lên, nhưng hét cũng tính một từ. "
  "Mít nhảy tưng tưng, nhất quyết giữ ba từ cuối."),
 ("viet_tay", "classroom", "write", 3, 1.10,
  "Chiều đó, để không lỡ lời, Mít viết lên mu bàn tay một lời nhắc thật to. Viết xong, cậu gật gù hài lòng. "
  "Rồi theo thói quen đọc bài, Mít nhìn dòng chữ và đọc thành tiếng: “Không được nói!” "
  "Ba từ cuối biến mất. Con số tụt về không. Lời hứa tối nay... biết nói sao đây?"),
 ("la_thu", "dining_night", "letter", 0, 0.95,
  "Tối về, mẹ đã ngồi chờ bên mâm cơm, đúng như lời hẹn. Mẹ hỏi: “Rồi, con định nói gì?” "
  "Mít mở miệng. Chỉ có im lặng. Cậu lấy giấy bút, viết thật chậm: "
  "“Con xin lỗi vì tối qua đã cáu với mẹ. Con thương mẹ nhiều lắm.” "
  "Mẹ đọc đi đọc lại, mắt đỏ hoe. Rồi mẹ viết đáp: “Mẹ biết. Nhưng lần sau, để dành cho mẹ vài từ nhé.”"),
 ("twist", "dining", "hug", 20, 0.98,
  "Hôm sau, Mít vẫn nói nhiều nhất thị trấn. Nhưng tối về, trên đầu cậu vẫn còn đúng số ba. "
  "Mít nói thật rõ, thật chậm: “Con thương mẹ.” Rồi điều bất ngờ nhất xảy ra. "
  "Trên đầu mẹ cũng hiện số ba. Mẹ mỉm cười: “Mẹ thương con.” "
  "Hóa ra mẹ cũng để dành ba từ cuối cho Mít. "
  "Nếu chỉ được giữ lại ba từ cuối cùng, bạn sẽ dành cho ai?"),
]
# thoai dem: (canh index, cum thoai, badge truoc, badge sau)
COUNTED = [(1, "Tối nay chờ con!", 20, 16),
           (3, "Thưa cô, con nghĩ đáp án là số bảy.", 16, 7),
           (3, "Tẩy đây, cầm đi.", 7, 3),
           (5, "Không được nói!", 3, 0),
           (7, "Con thương mẹ.", 3, 0)]
if __name__ == '__main__':
    total = sum(len(s[5].split()) for s in SCENES)
    print('words', total)
    for s in SCENES: print(s[0], len(s[5].split()))
