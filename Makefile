# Two Voices: singalong cartridges for the Atari 2600, one per volume.
#   make              build every volume: build/two-voices-<volume>.bin
#   make test         check every volume in two emulators (vcsemu and 6502.ts)
#   make preview      test, then MP3s and screenshots into preview/<volume>/
#   make sheet        the sprite library's contact sheet: preview/sprites.png
#   make songbooks    an A5 songbook per volume, and one of every song, in site/songbooks/
#                     (the words from the song files; needs Google Chrome and pypdf)
#   make print        box art and cartridge labels for every volume, in site/print/<volume>/
#                     (the paintings are art/<volume>.png; see art/README.md)
#   make stella       build and open one volume in Stella (VOL=christmas)
#   make mix          the files for the Build your own page: site/mix/kit.zip and songs.json
#                     (measures every song's size, so it takes a few minutes)
#   make VOLUMES=sea-shanties test     work on one volume
# Builds with dasm if it is installed, else tools/asm2600.py.

VOLUMES ?= christmas sea-shanties birthday-party nursery-rhymes marching music-hall around-the-world campfire hymns originals \
           lullabies bush-songs classics
VOL     ?= christmas
PYTHON  ?= python3
SOURCES := $(wildcard src/*.asm src/*.inc sprites/*.txt) tools/songc.py tools/build.py \
           tools/picc.py tools/spritec.py

all: $(VOLUMES:%=build/two-voices-%.bin)

build/two-voices-%.bin: songs/%.txt scenes/%.txt $(SOURCES)
	$(PYTHON) tools/build.py $*
	cp build/$*/report.md build/two-voices-$*.md

test: all
	@for v in $(VOLUMES); do $(PYTHON) tools/test_rom.py $$v || exit 1; done

preview: test
	@for v in $(VOLUMES); do \
		mkdir -p preview/$$v; \
		for f in build/$$v/audio/*.wav; do \
			n=$$(basename $${f%.wav}); \
			ffmpeg -loglevel error -y -i $$f -af "highpass=f=30,lowpass=f=12000" -ar 44100 -b:a 160k preview/$$v/$$n.mp3; \
		done; \
		cp build/$$v/screens/*.png preview/$$v/; \
	done

sheet:
	$(PYTHON) tools/spritec.py --sheet preview/sprites.png

songbooks:
	$(PYTHON) tools/songbook.py

posters:
	$(PYTHON) tools/poster.py

print:
	$(PYTHON) tools/compose_print.py

stella: build/two-voices-$(VOL).bin
	stella build/two-voices-$(VOL).bin

mix:
	$(PYTHON) tools/mix.py --kit

.PHONY: print posters all test preview sheet songbooks stella mix
