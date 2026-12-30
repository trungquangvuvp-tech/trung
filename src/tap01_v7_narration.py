# Loi ke tap 1 ban 7: format moi - mo dau bang cau hook chu de, loi dai
# ~900 tu, nhieu dau phay, 8 canh dai, dem 20->16->7->3->0, twist me 3 tu.
# (ten, boi canh, hanh dong, badge dau, toc do giong, loi ke)
SCENES = [
 ("hook", "bedroom", "wave", 20, 1.15,
  "Mỗi người chỉ được nói hai mươi từ mỗi ngày. "
  "Ở thị trấn của Mít, trên đầu ai cũng có một con số nhỏ, con số ấy đếm từng lời nói, và mỗi lần mở miệng, nó lại tụt xuống một ít. "
  ""
  "Chữ viết thì không bị tính, viết bao nhiêu cũng được, nhưng Mít, cậu bé nói nhiều nhất thị trấn, lại ghét viết hơn bất cứ thứ gì trên đời. Khi con số về không, dù muốn nói đến mấy, miệng cũng chỉ phát ra im lặng, còn người đối diện thì chẳng nghe thấy gì ngoài tiếng gió. Vậy mà hôm nay, Mít có một điều rất quan trọng, một điều cậu nhất định phải nói với mẹ, trước khi ngày dài kết thúc. "
  ""),
 ("loi_hen", "bedroom", "wave", 20, 1.15,
  "Tối qua, trong lúc mệt và cáu, Mít đã nói với mẹ những lời không hay, rồi bỏ lên phòng, đóng sầm cửa lại, chẳng thèm xin lỗi một câu. "
  "Mít đứng ở cửa, ba lô đeo lệch một bên, lòng nặng trĩu, vì cậu biết mình sai, mà lại chẳng biết bắt đầu từ đâu. Sáng nay thức dậy, mẹ vẫn nấu bữa sáng như mọi ngày, vẫn để phần bánh Mít thích nhất, nhưng mẹ ít nhìn Mít hơn, và nụ cười của mẹ cũng buồn hơn mọi khi. "
  ""
  "Trước khi chạy đi học, Mít quay lại, nói thật rõ, thật chậm: “Tối nay chờ con!” "
  "Bốn từ bay đi, con số trên đầu tụt từ hai mươi xuống mười sáu. "
  "Mười sáu từ còn lại, Mít phải giữ thật kỹ, vì tối nay, cậu sẽ dùng chúng để nói điều quan trọng nhất với mẹ."),
 ("duong", "street", "walk", 16, 1.15,
  "Trên đường đến trường, nắng sớm rải vàng trên mái nhà, chim hót líu lo trên cành cây, còn Mít thì mím chặt miệng, như đang ngậm một viên kẹo thật to. "
  "Bơ, cậu bạn thân nhất của Mít, chạy từ phía sau tới, vừa chạy vừa kể chuyện trận bóng hôm qua, kể say sưa, kể không ngừng nghỉ. "
  ""
  "Bơ hỏi Mít có xem không, hỏi đội nào thắng, hỏi đủ thứ trên đời, nhưng Mít chỉ cười, chỉ vẫy tay, chỉ gật đầu, nhất quyết không mở miệng. Đi ngang hàng xôi, bác bán xôi hỏi hôm nay ăn xôi gì, Mít lắc đầu, xua tay, rồi chạy vội qua, như thể chỉ cần đứng lại thêm một giây, lời nói sẽ tự chạy ra mất. "
  "Giữ từ, với Mít lúc này, giống như giữ tiền tiêu vặt trong túi áo rách, phải cẩn thận từng chút một, không được tiêu hoang dù chỉ một từ. "
  ""),
 ("lop", "classroom", "raise", 16, 1.15,
  "Nhưng đời không dễ như Mít nghĩ, vì ngay tiết học đầu tiên, khi cả lớp đang im phăng phắc, cô giáo bỗng gọi đúng tên Mít. "
  ""
  "Mít giật mình, tim đập thình thịch, cả lớp quay lại nhìn, còn con số mười sáu trên đầu cậu thì như đang nhấp nháy, chờ đợi. Không trả lời thì không được, mà trả lời thì mất từ, Mít đành đứng bật dậy, đáp thật to, thật rõ: “Thưa cô, con nghĩ đáp án là số bảy.” "
  "Đáp án đúng, cả lớp vỗ tay, cô giáo mỉm cười khen ngợi, nhưng Mít thì ngồi xuống thật chậm, vì chín từ vừa bay mất, chỉ còn lại bảy từ. "
  ""
  "Giờ ra chơi, Bơ chạy tới, chìa tay ra, hỏi mượn cục tẩy, vì tẩy của Bơ đã lăn đi đâu mất. Mít định gật đầu cho xong, định đưa tẩy trong im lặng, nhưng cái miệng nhanh hơn cái đầu, cậu nói ngay: “Tẩy đây, cầm đi.” "
  "Bốn từ nữa biến mất, con số tụt xuống ba, và Mít đứng sững giữa sân trường, vì ba từ cuối cùng này, chính là ba từ cậu dành cho mẹ."),
 ("banh", "stall", "jump", 3, 1.15,
  "Tan học, trên đường về, Mít đi ngang hàng bánh quen thuộc, nơi mùi bánh nóng thơm phức, bay xa cả một góc phố. "
  "Người bán bánh nhìn Mít, cười hiền, rồi hỏi: hôm nay ăn bánh cay không cháu, bánh vừa ra lò, ngon lắm đấy. "
  "Mít nuốt nước bọt, bụng kêu rột rột, nhưng cậu không dám mở miệng, chỉ gật đầu thật mạnh, gật đến mức mũ cũng sắp rơi xuống. "
  "Chiếc bánh cay hơn mọi ngày, cay xè đầu lưỡi, cay đến chảy nước mắt, cay đến mức Mít muốn hét lên thật to cho đỡ cay. "
  "Nhưng hét cũng tính là một từ, mà Mít chỉ còn đúng ba từ, ba từ cho mẹ, nên cậu nhảy tưng tưng tại chỗ, quạt tay lia lịa, mặt đỏ bừng, nhất quyết không kêu một tiếng. "
  ""),
 ("viet_tay", "classroom", "write", 3, 1.15,
  "Chiều hôm đó, quay lại lớp học, Mít sợ mình lại lỡ lời như lúc cho Bơ mượn tẩy, nên cậu lấy bút, viết lên mu bàn tay một lời nhắc thật to, thật đậm. "
  ""
  "Viết xong, Mít ngắm nghía bàn tay, gật gù hài lòng, tự nhủ rằng chỉ cần nhìn vào tay là nhớ, không thể nào quên được. Nhưng thói quen đọc bài thành tiếng, thói quen bao nhiêu năm nay, lại phản bội Mít vào đúng lúc quan trọng nhất. "
  "Cậu nhìn dòng chữ trên tay, rồi theo thói quen, đọc to lên như đọc bài trên bảng: “Không được nói!” "
  "Ba từ cuối cùng biến mất, con số trên đầu tụt thẳng về không, đỏ rực, im lặng, như một dấu chấm hết. "
  ""),
 ("la_thu", "dining_night", "letter", 0, 1.15,
  "Tối hôm ấy, mẹ đã ngồi chờ bên mâm cơm, đúng như lời hẹn buổi sáng, cơm vẫn còn nóng, canh vẫn còn bốc khói, và ghế của Mít vẫn để trống, chờ cậu về. "
  ""
  "Mít bước vào, ngồi xuống đối diện mẹ, hai tay đặt trên đầu gối, lòng hồi hộp như sắp làm bài kiểm tra. Mẹ nhìn Mít, nhẹ nhàng hỏi: rồi, con định nói gì với mẹ, mẹ chờ con từ sáng đến giờ đấy. "
  "Mít mở miệng, cố gắng thật nhiều, nhưng không một tiếng nào phát ra, chỉ có im lặng, và con số không đỏ rực trên đầu. "
  "Lần đầu tiên trong đời, cậu bé ghét viết nhất thị trấn lại tự lấy giấy bút, viết thật chậm, thật nắn nót, từng chữ một, như sợ viết sai sẽ làm mẹ buồn thêm. "
  "Trong thư, Mít viết: “Con xin lỗi vì tối qua đã cáu với mẹ. Con thương mẹ nhiều lắm.” "
  "Mẹ cầm lá thư, đọc đi đọc lại, đọc thật lâu, mắt đỏ hoe, rồi mẹ cũng lấy bút, viết đáp lại cho Mít: “Mẹ biết. Nhưng lần sau, để dành cho mẹ vài từ nhé.”"),
 ("twist", "dining", "hug", 20, 1.15,
  "Hôm sau, thị trấn lại bắt đầu một ngày mới, con số trên đầu mọi người lại trở về hai mươi, và Mít vẫn là cậu bé nói nhiều nhất phố. "
  ""
  "Cậu chào bác bán xôi, cậu kể chuyện với Bơ, cậu trả lời cô giáo, nói cười rộn ràng như chưa từng có ngày hôm qua. Nhưng có một điều đã khác, vì dù nói nhiều đến đâu, Mít cũng luôn dừng lại đúng lúc, luôn giữ lại ba từ cuối cùng, không bao giờ tiêu hết. "
  "Tối hôm ấy, bên mâm cơm ấm cúng, trên đầu Mít vẫn còn đúng số ba, và cậu nhìn mẹ, nói thật rõ, thật chậm, từng từ một: “Con thương mẹ.” "
  ""
  "Rồi điều bất ngờ nhất xảy ra, vì trên đầu mẹ, con số ba cũng hiện lên, sáng rõ, như thể mẹ đã chờ khoảnh khắc này từ rất lâu rồi. "
  "Mẹ mỉm cười, vòng tay ôm Mít vào lòng, rồi nói: “Mẹ thương con.” "
  "Hóa ra, suốt bao nhiêu ngày qua, mẹ cũng luôn để dành ba từ cuối cùng, ba từ không dành cho ai khác, chỉ dành riêng cho Mít mà thôi. "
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
