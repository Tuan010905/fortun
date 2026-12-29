/** Khi nào lời mời ly trà được tự hiện. Cả đời máy chỉ một lần, nên thà không hiện còn hơn hiện sai lúc. */
export const DU_GIAY = 300;                 // khoảng 5 phút lướt thật, không tính lúc rời máy
const VANG = 60_000, NGUNG = 1_500;         // quá một phút không chạm gì thì coi như đã rời máy; đang chạm dở thì chờ ngừng tay kẻo bấm nhầm
const GO_XONG = 20_000;                     // không gõ gì chừng này thì coi như đã gõ xong; con trỏ có thể nằm lại trong ô rất lâu

/** Số mili giây cộng vào giờ lướt giữa hai nhịp đếm: máy bận, nhịp thưa vẫn tính đủ; máy vừa ngủ dậy thì không tính cả giấc ngủ. */
export const congThem = (truoc: number, nay: number) => Math.min(Math.max(nay - truoc, 0), 5_000);

/** nghi: số mili giây từ lần chạm, cuộn, gõ gần nhất. hien: trang đang mở trước mắt. */
export const dangLuot = (x: { nghi: number; hien: boolean }) => x.hien && x.nghi <= VANG;

/** go: số mili giây từ lần gõ hoặc chọn trong ô gần nhất. ban: đang mở hộp khác, hoặc đang xem hồ sơ của trẻ em. */
export const nenMoi = (x: { giay: number; nghi: number; go: number; hien: boolean; ban: boolean }) =>
  dangLuot(x) && x.giay >= DU_GIAY && x.nghi >= NGUNG && x.go >= GO_XONG && !x.ban;
