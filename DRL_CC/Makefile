KBUILD_EXTRA_SYMBOLS := /usr/src/linux-headers-$(shell uname -r)/Module.symvers
obj-m +=drl.o

all:
	make -C /lib/modules/$(shell uname -r)/build M=$(PWD) modules

clean:
	make -C /lib/modules/$(shell uname -r)/build M=$(PWD) clean
