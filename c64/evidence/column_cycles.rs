use emu6502::cpu::Mos6502;
use emucore::{byteorder::LittleEndian, cpu::Cpu, mem::MemBlock};
fn main() {
    let image = std::fs::read("game.bin").unwrap();
    let mut cpu = Mos6502::new(MemBlock::<LittleEndian>::new("scratch", false, &(0..65536)));
    cpu.bus.data[0x820..0x820 + image.len()].copy_from_slice(&image);
    for left in [0, 1, 40, 168, 169, 200, 207] {
        for copied in 0..=40 {
            for cleared in 0..=40 - copied {
                let m = &mut cpu.bus.data;
                m[0xb8b9] = left as u8;
                m[0xb837] = 10;
                for i in 0..40 {
                    m[0x300 + left + i] = if i < copied { 10 } else { 9 };
                    m[0x240 + i] = if i < copied + cleared { 255 } else { 0 };
                }
                cpu.r.pc = 0x119d;
                let mut ticks = 0;
                while cpu.r.pc != 0x127d {
                    ticks += cpu.step().unwrap().cycles;
                    assert!(ticks < 8000);
                }
                ticks += cpu.step().unwrap().cycles;
                assert_eq!(
                    ticks,
                    1605 + 134 * copied as u64 + 83 * cleared as u64,
                    "left {left}, copy {copied}, clear {cleared}"
                );
            }
        }
    }
    println!("6027 cycle checks passed");
}
