; rows.inc: each mode's start screen, its rows from the top (RK_..., in
; layout.inc), four a mode, and how many it has. In bank 0 (the start
; screen's kernel) and in the logic bank (its controls).
RowKind     .byte RK_SONG, RK_PIC, RK_START, RK_START       ; SING
            .byte RK_SONG, RK_LEVEL, RK_STICK, RK_START     ; PLAY
            .byte RK_SONG, RK_PLIST, RK_PIC, RK_START       ; LISTEN
NRows       .byte 3, 4, 4
