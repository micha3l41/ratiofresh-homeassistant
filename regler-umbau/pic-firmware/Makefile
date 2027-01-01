# HEX mit SDCC (PIC18-Port noetig):  make SDCC=/opt/sdcc/bin/sdcc CHIP=18f4620
SDCC ?= sdcc
CHIP ?= 18f4520
F = --use-non-free -mpic16 -p$(CHIP) --std-c99 --opt-code-size --fomit-frame-pointer --pstack-model=small --obanksel=9 --optimize-cmp --optimize-df
O = $(patsubst src/%.c,build/%.o,$(wildcard src/*.c))
build/ratiofresh.hex: $(O)
	$(SDCC) $(F) --use-crt=crt0iz.o -Wl-m -o $@ $(O) 2>&1 | grep -v 'default linker' || true
	@test -f $@
build/%.o: src/%.c src/app.h src/hal.h
	@mkdir -p build
	$(SDCC) $(F) -c $< -o $@ 2>&1 | grep -vE 'Message|^$$' || true
clean:
	rm -rf build
