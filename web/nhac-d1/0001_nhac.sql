-- phut: phút trong ngày theo UTC; gui_luc, thu_luc: số phút kể từ 1970
CREATE TABLE nhac (
  dia_chi TEXT PRIMARY KEY,
  phut INTEGER NOT NULL,
  gui_luc INTEGER NOT NULL,
  thu_luc INTEGER NOT NULL DEFAULT 0,
  loi INTEGER NOT NULL DEFAULT 0
) WITHOUT ROWID;
