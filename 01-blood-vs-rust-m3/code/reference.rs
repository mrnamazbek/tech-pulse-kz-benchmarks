use std::time::Instant;
use std::hint::black_box;

fn main() {
    let n = 10_000_000;
    let mut orders: Vec<u64> = Vec::with_capacity(n);
    let mut state = 12345_u64;
    for _ in 0..n {
        state = (state * 48271) % 2147483647;
        orders.push(state);
    }
    for k in 0..12 {
        let start = Instant::now();
        let mut sum = 0_u64;
        for &row in black_box(&orders) {
            let cents = row / 256;
            if cents >= 4194304 {
                sum += cents;
            }
        }
        black_box(sum);
        let middle = Instant::now();
        let mut groups = vec![0_u64; 256];
        for &row in black_box(&orders) {
            groups[(row % 256) as usize] += row / 256;
        }
        black_box(&groups);
        let end = Instant::now();
        print!("{} {} {} {}", k, (middle-start).as_nanos(), (end-middle).as_nanos(), sum);
        for x in groups { print!(" {}", x); }
        println!();
    }
}
