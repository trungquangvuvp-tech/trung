# Loi ke tap 1 ban 4: mo rong tu ban 3, giu phep dem 4+9+4+3=20.
# (ten canh, boi canh, hanh dong, so dem, loi ke)
SCENES = [
 ("luat", "street", "walk", 20,
  "Ở thị trấn này, mỗi người chỉ được nói hai mươi từ mỗi ngày. Trên đầu ai cũng có một con số đếm ngược sáng rực. "
  "Nói hết hai mươi từ, miệng vẫn mở được, nhưng chỉ phát ra tiếng im lặng. Chữ viết không tính, nhưng có một cậu bé ghét viết hơn bất cứ thứ gì."),
 ("mit_sang", "bedroom", "wave", 20,
  "Cậu bé ấy tên là Mít, người nói nhiều nhất thị trấn. Sáng nào cậu cũng tiêu sạch từ trước bữa sáng: kể giấc mơ, "
  "chào con mèo hàng xóm, rồi cãi nhau với cái chuông báo thức. Mẹ chỉ tay lên con số trên đầu, Mít cười toe, vì ngày mai lại có hai mươi từ mới."),
 ("khuc_mac", "dining", "idle", 20,
  "Nhưng sáng nay thì khác. Từ tối qua, mẹ ít nhìn Mít hơn hẳn. Hôm qua, chỉ vì mẹ nhắc đi tắm sớm, Mít đã cáu gắt, "
  "nói một câu rất nặng lời rồi đóng sầm cửa. Cả đêm cậu trằn trọc. Sáng nay, Mít quyết định phải nói với mẹ một điều rất quan trọng."),
 ("loi_hen", "door", "wave", 16,
  "Trước khi đi học, Mít đứng ở cửa, hít một hơi thật sâu rồi dặn mẹ: “Tối nay chờ con!” "
  "Chỉ bốn từ thôi, nhưng đó là lời hứa lớn nhất của cậu. Còn mười sáu từ, chỉ cần hôm nay ít nói một chút, tối về cậu sẽ nói được điều quan trọng nhất."),
 ("di_hoc", "street", "walk", 16,
  "Trên đường đến trường, Mít miệng mím chặt như ngậm viên kẹo. Bác bán xôi hỏi ăn gì, cậu lắc đầu. "
  "Bạn bè đạp xe ngang qua trêu chọc, cậu chỉ vẫy tay. Cậu thầm nghĩ, giữ từ cũng giống giữ tiền tiêu vặt, không được tiêu hoang."),
 ("co_giao", "classroom", "raise", 7,
  "Nhưng đến lớp, kế hoạch của Mít gặp nạn ngay tiết đầu. Cô giáo bất ngờ gọi tên, hỏi một câu khó. Cả lớp quay lại nhìn. "
  "Mít bật dậy đáp thật to: “Thưa cô, con nghĩ đáp án là số bảy.” Đáp án đúng, nhưng trên đầu cậu chỉ còn bảy."),
 ("bo", "schoolyard", "run", 3,
  "Giờ ra chơi, Bơ, cậu bạn thân nhất, chạy tới hỏi mượn cục tẩy. Mít định chỉ gật đầu, nhưng miệng nhanh hơn cái đầu: "
  "“Tẩy đây, cầm đi.” Bốn từ nữa ra đi. Trên đầu cậu chỉ còn đúng số ba, mà ba từ ấy là dành cho mẹ."),
 ("banh_cay", "stall", "shake", 3,
  "Tan học, đi ngang hàng bánh thơm phức, người bán hỏi: ăn cay không cháu? Còn đúng ba từ, Mít không dám mở miệng, chỉ gật đầu thật mạnh. "
  "Bánh cay đến mức nước mắt chảy ròng ròng. Cậu muốn hét lên, nhưng hét cũng tính một từ, đành nhảy tưng tưng chịu trận."),
 ("viet_tay", "classroom", "write", 3,
  "Chiều đó, cả lớp tranh nhau kể chuyện cuối tuần, riêng Mít ngồi im như tượng, hai tay bịt miệng. "
  "Để không lỡ lời, cậu viết lên mu bàn tay một lời nhắc thật to. Viết xong, cậu gật gù hài lòng. Ba từ cuối vẫn còn nguyên."),
 ("doc_thanh_tieng", "classroom", "stand", 0,
  "Nhưng vừa viết xong, theo thói quen đọc bài, Mít nhìn dòng chữ trên tay rồi đọc thành tiếng: “Không được nói!” "
  "Ba từ cuối biến mất ngay trước mắt. Con số trên đầu tụt về số không. Mít chết lặng. Lời hứa tối nay, cậu biết nói sao đây?"),
 ("so_khong", "dining", "write", 0,
  "Tối về, mẹ đã ngồi chờ sẵn bên mâm cơm, đúng như lời hẹn. Mẹ mỉm cười hỏi: “Rồi, con định nói gì?” "
  "Mít mở miệng, chỉ có im lặng. Số không. Cậu chạy vào phòng, lấy giấy bút, viết thật chậm: “Con xin lỗi vì tối qua đã cáu với mẹ. Con thương mẹ nhiều lắm.”"),
 ("me_doc_thu", "dining", "letter", 0,
  "Mẹ cầm tờ giấy, đọc đi đọc lại. Mắt mẹ đỏ hoe, nhưng mẹ không khóc, chỉ mỉm cười rất hiền. "
  "Rồi mẹ viết đáp lại: “Mẹ biết. Nhưng lần sau, để dành cho mẹ vài từ nhé.” Mít đọc xong, gật đầu lia lịa, mắt cũng rưng rưng."),
 ("tu_hom_do", "street", "walk", 3,
  "Từ hôm đó, Mít vẫn nói nhiều nhất thị trấn. Cậu vẫn kể giấc mơ, chào con mèo, cãi nhau với chuông báo thức. "
  "Nhưng dù ngày có chuyện gì, tối nào về nhà, trên đầu cậu cũng còn đúng số ba. Ba từ ấy, cậu không bao giờ tiêu hoang nữa."),
 ("ket", "dining", "hug", 3,
  "Và ba từ ấy, tối nào Mít cũng dành cho mẹ, nói thật rõ, thật chậm: “Con thương mẹ.” "
  "Còn bạn, nếu mỗi ngày chỉ có hai mươi từ, bạn sẽ để dành ba từ cuối cùng cho ai? Hãy kể cho mình nghe ở phần bình luận nhé."),
]
SPOKEN = ["Tối nay chờ con!", "Thưa cô, con nghĩ đáp án là số bảy.", "Tẩy đây, cầm đi.", "Không được nói"]
