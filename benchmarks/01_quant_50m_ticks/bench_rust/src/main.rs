use std::env;
use std::fs::File;
use std::io::Read;
use std::time::Instant;

fn main() {
    let path = env::args().nth(1).unwrap_or_else(|| "ticks_10m.bin".to_string());
    let mut file = File::open(&path).expect("failed to open tick file");

    const CHUNK_BYTES: usize = 65536 * 64; // 4 MB
    let mut buf = vec![0u8; CHUNK_BYTES];

    let alpha: f64 = 2.0 / 21.0;
    let one_m_alpha: f64 = 1.0 - alpha;
    let mut ema: f64 = 0.0;
    let mut spread_sum: f64 = 0.0;
    let mut max_spread: f64 = 0.0;
    let mut imb_sum: f64 = 0.0;
    let mut total: u64 = 0;

    let t0 = Instant::now();
    loop {
        let n = file.read(&mut buf).expect("read error");
        if n == 0 {
            break;
        }
        for chunk in buf[..n].chunks_exact(64) {
            let ltp = f64::from_le_bytes(chunk[16..24].try_into().unwrap());
            let bid = f64::from_le_bytes(chunk[24..32].try_into().unwrap());
            let ask = f64::from_le_bytes(chunk[32..40].try_into().unwrap());
            let bq = u32::from_le_bytes(chunk[40..44].try_into().unwrap()) as f64;
            let aq = u32::from_le_bytes(chunk[44..48].try_into().unwrap()) as f64;

            if total == 0 {
                ema = ltp;
            } else {
                ema = one_m_alpha * ema + alpha * ltp;
            }
            let sp = ask - bid;
            spread_sum += sp;
            if sp > max_spread {
                max_spread = sp;
            }
            imb_sum += (bq - aq) / (bq + aq);
            total += 1;
        }
    }
    let dt_ms = t0.elapsed().as_secs_f64() * 1000.0;
    let gb = (total as f64 * 64.0) / (1024.0 * 1024.0 * 1024.0);
    println!("Rust --release Benchmark (chunks_exact)");
    println!("  Ticks       : {} ({:.2} MB)", total, gb * 1024.0);
    println!("  Time        : {:.2} ms ({:.2} GiB/s)", dt_ms, gb / (dt_ms / 1000.0));
    println!("  Final EMA   : {:.6}", ema);
    println!("  Mean Spread : {:.6} (Max: {:.6})", spread_sum / (total as f64), max_spread);
    println!("  Imb Sum     : {:.6}", imb_sum);
}
