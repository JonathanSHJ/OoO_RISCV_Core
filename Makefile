# make ref       build smoke.S and save its clean Spike log
# make selftest  prove the checker catches planted faults
CC     := riscv64-elf-gcc
CFLAGS := -march=rv32im -mabi=ilp32 -nostdlib -nostartfiles -T tests/asm/link.ld
B      := build

.PHONY: ref selftest clean
.DELETE_ON_ERROR:
.SECONDARY:            # keep the .elf files, they are needed for objdump
ref: $(B)/smoke.ref.log

selftest: $(B)/smoke.ref.log
	python3 tools/selftest.py $<

$(B)/%.elf: tests/asm/%.S tests/asm/link.ld
	@mkdir -p $(B)
	$(CC) $(CFLAGS) $< -o $@

$(B)/%.ref.log: $(B)/%.elf tools/spike_ref.py tools/commitlog.py
	python3 tools/spike_ref.py $< $@

clean:
	rm -rf $(B)
