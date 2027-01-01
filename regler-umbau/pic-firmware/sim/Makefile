SRC=../src/main.c ../src/io.c ../src/rtc.c ../src/control.c ../src/params.c ../src/text.c ../src/ui.c ../src/serial.c hal_pc.c test.c
test: $(SRC)
	gcc -std=c99 -O1 -g -Wall -Wextra -fsanitize=address,undefined -DSIMULATION -o test $(SRC)
	./test
