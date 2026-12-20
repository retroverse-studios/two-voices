# Atari 2600 Christmas Carols
#   make          build build/carols.bin (uses dasm if installed, else tools/asm2600.py)
#   make test     run the emulation checks and render previews into build/
#   make preview  encode build/*.wav to MP3 (needs ffmpeg)
#   make stella   build and launch in Stella

DASM   ?= dasm
PYTHON ?= python3

all: build/carols.bin

src/music.inc: songs/carols.txt tools/carolc.py
	@mkdir -p build
	$(PYTHON) tools/carolc.py songs/carols.txt -o src/music.inc -r build/tuning.md

build/carols.bin: src/carols.asm src/music.inc
	@mkdir -p build
	@if command -v $(DASM) >/dev/null 2>&1; then \
		$(DASM) src/carols.asm -Isrc -f3 -obuild/carols.bin -lbuild/carols.lst -sbuild/carols.sym; \
	else \
		echo "dasm not found, using tools/asm2600.py"; \
		$(PYTHON) tools/asm2600.py src/carols.asm -o build/carols.bin -l build/carols.lst; \
	fi

test: build/carols.bin
	$(PYTHON) tools/test_rom.py build/carols.bin --out build

preview: test
	cd build && for f in *.wav; do \
		ffmpeg -loglevel error -y -i $$f -af "highpass=f=30,lowpass=f=12000" -ar 44100 -b:a 160k $${f%.wav}.mp3; \
	done

stella: build/carols.bin
	stella build/carols.bin

clean:
	rm -f build/*.bin build/*.lst build/*.sym build/*.wav build/*.mp3 build/*.png

.PHONY: all test preview stella clean
